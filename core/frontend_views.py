"""
前端页面视图

渲染 HTML 模板
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta

from .models import Restaurant, Dish, Review, Favorite
from users.models import DiningHistory, UserProfile
from users.validators import validate_hust_student_id


def home(request):
    """首页"""
    restaurants = Restaurant.objects.filter(rating_level__gte=2)[:10]
    return render(request, 'home.html', {
        'restaurants': restaurants
    })


def search(request):
    """搜索页"""
    query = request.GET.get('q', '').strip()
    restaurants = []
    dishes = []
    
    if query:
        # 搜索餐厅
        restaurants = Restaurant.objects.filter(
            Q(name__icontains=query) | 
            Q(location__icontains=query) |
            Q(category__icontains=query) |
            Q(tags__name__icontains=query)
        ).distinct()[:20]
        
        # 搜索菜品
        dishes = Dish.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        ).select_related('restaurant')[:20]
    
    return render(request, 'search.html', {
        'query': query,
        'restaurants': restaurants,
        'dishes': dishes
    })


def discover(request):
    """发现页 - 支持筛选"""
    filter_type = request.GET.get('filter', 'all')
    
    restaurants = Restaurant.objects.all()
    
    # 根据筛选条件过滤
    if filter_type == 'canteen':
        restaurants = restaurants.filter(is_canteen=True)
    elif filter_type == 'takeout':
        restaurants = restaurants.filter(is_takeout=True)
    elif filter_type == 'rating-5':
        restaurants = restaurants.filter(rating_level=5)
    elif filter_type == 'rating-4':
        restaurants = restaurants.filter(rating_level=4)
    elif filter_type == 'rating-3':
        restaurants = restaurants.filter(rating_level=3)
    
    return render(request, 'discover.html', {
        'restaurants': restaurants,
        'current_filter': filter_type
    })


def restaurant_detail(request, pk):
    """餐厅详情页"""
    restaurant = get_object_or_404(Restaurant, pk=pk)
    dishes = restaurant.dishes.all()
    reviews = restaurant.reviews.filter(status__in=['approved', 'featured']).select_related('user')
    
    is_favorited = False
    if request.user.is_authenticated:
        is_favorited = Favorite.objects.filter(user=request.user, restaurant=restaurant).exists()
    
    return render(request, 'restaurant_detail.html', {
        'restaurant': restaurant,
        'dishes': dishes,
        'reviews': reviews,
        'is_favorited': is_favorited
    })


def ai_chat(request):
    """AI 对话页"""
    return render(request, 'ai_chat.html')


def delivery(request):
    """外卖红黑榜"""
    can_enter_restaurants = Restaurant.objects.filter(is_takeout=True, takeout_can_enter=True)
    outside_restaurants = Restaurant.objects.filter(is_takeout=True, takeout_can_enter=False)
    
    return render(request, 'delivery.html', {
        'can_enter_restaurants': can_enter_restaurants,
        'outside_restaurants': outside_restaurants
    })


def profile(request):
    """个人中心"""
    return render(request, 'profile.html')


def user_login(request):
    """登录"""
    if request.user.is_authenticated:
        return redirect('home')
    
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            error = '用户名或密码错误'
    
    return render(request, 'login.html', {'error': error})


def user_logout(request):
    """退出登录"""
    logout(request)
    return redirect('home')


def user_register(request):
    """注册"""
    if request.user.is_authenticated:
        return redirect('home')
    
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        student_id = request.POST.get('student_id', '').strip()
        
        if password != password2:
            error = '两次密码不一致'
        elif len(password) < 6:
            error = '密码至少6位'
        elif User.objects.filter(username=username).exists():
            error = '用户名已存在'
        elif student_id:
            # 验证学号格式
            is_valid, error_msg = validate_hust_student_id(student_id)
            if not is_valid:
                error = f'学号格式错误：{error_msg}'
            # 检查学号是否已被使用
            elif UserProfile.objects.filter(student_id__iexact=student_id.upper()).exists():
                error = '该学号已被其他账号绑定'
        
        if not error:
            # 创建用户
            user = User.objects.create_user(username=username, email=email, password=password)
            
            # 创建或更新用户画像，保存学号
            profile, created = UserProfile.objects.get_or_create(user=user)
            if student_id:
                profile.student_id = student_id.upper()
                profile.save(update_fields=['student_id'])
            
            login(request, user)
            return redirect('home')
    
    return render(request, 'register.html', {'error': error})


@login_required
def write_review(request, pk):
    """写评价页面"""
    restaurant = get_object_or_404(Restaurant, pk=pk)
    return render(request, 'write_review.html', {
        'restaurant': restaurant
    })


@login_required
@require_POST
def submit_review(request, pk):
    """提交评价"""
    restaurant = get_object_or_404(Restaurant, pk=pk)
    
    rating = request.POST.get('rating', 5)
    content = request.POST.get('content', '').strip()
    
    if len(content) < 10:
        return render(request, 'write_review.html', {
            'restaurant': restaurant,
            'error': '评价内容至少10个字'
        })
    
    # 检查是否为认证评论家
    is_certified = False
    if hasattr(request.user, 'profile'):
        is_certified = request.user.profile.is_certified_reviewer
    
    Review.objects.create(
        user=request.user,
        restaurant=restaurant,
        rating=int(rating),
        content=content,
        is_certified_review=is_certified,
        status='pending'
    )
    
    return redirect('restaurant_detail', pk=pk)


@login_required
@require_POST
def toggle_favorite(request, pk):
    """收藏/取消收藏 (AJAX)"""
    restaurant = get_object_or_404(Restaurant, pk=pk)
    
    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        restaurant=restaurant
    )
    
    if not created:
        favorite.delete()
        return JsonResponse({'status': 'unfavorited', 'message': '已取消收藏'})
    
    return JsonResponse({'status': 'favorited', 'message': '收藏成功'})


@login_required
def my_favorites(request):
    """我的收藏"""
    favorites = Favorite.objects.filter(user=request.user).select_related('restaurant')
    restaurants = [f.restaurant for f in favorites]
    return render(request, 'my_favorites.html', {
        'restaurants': restaurants
    })


@login_required
def my_reviews(request):
    """我的评价"""
    reviews = Review.objects.filter(user=request.user).select_related('restaurant')
    return render(request, 'my_reviews.html', {
        'reviews': reviews
    })


def vip_page(request):
    """VIP 权益页面"""
    return render(request, 'vip.html')


@login_required
def dining_history(request):
    """用餐记录页面"""
    history_list = DiningHistory.objects.filter(user=request.user).select_related('restaurant')
    return render(request, 'dining_history.html', {
        'history_list': history_list
    })


@login_required
def settings_page(request):
    """设置页面"""
    return render(request, 'settings.html')


def weekly_top(request):
    """本周红榜"""
    # 计算本周的开始和结束日期
    today = timezone.now().date()
    week_start = today - timedelta(days=today.weekday())  # 本周一
    week_end = week_start + timedelta(days=6)  # 本周日
    
    # 获取评级 >= 3 的餐厅，按评级和收藏数排序
    top_restaurants = Restaurant.objects.filter(
        rating_level__gte=3
    ).annotate(
        favorite_count=Count('favorited_by')
    ).order_by('-rating_level', '-favorite_count', '-weight')[:10]
    
    return render(request, 'weekly_top.html', {
        'top_restaurants': top_restaurants,
        'week_start': week_start,
        'week_end': week_end
    })