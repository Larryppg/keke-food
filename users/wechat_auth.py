"""
微信登录接口 (预留)

服务器上线后配置:
1. 在微信开放平台注册应用，获取 AppID 和 AppSecret
2. 配置回调域名
3. 在 settings.py 中添加配置:
   WECHAT_APP_ID = 'your_app_id'
   WECHAT_APP_SECRET = 'your_app_secret'
   WECHAT_REDIRECT_URI = 'https://yourdomain.com/auth/wechat/callback/'

微信登录流程:
1. 用户点击"微信登录"，跳转到微信授权页面
2. 用户同意授权后，微信回调到我们的服务器，携带 code
3. 服务器用 code 换取 access_token 和 openid
4. 根据 openid 查找或创建用户，完成登录
"""

import hashlib
import time
from urllib.parse import urlencode
from django.conf import settings
from django.shortcuts import redirect
from django.http import JsonResponse
from django.contrib.auth import login
from django.contrib.auth.models import User

from .models import UserProfile


# 微信登录配置（服务器上线后在 settings.py 中配置）
WECHAT_APP_ID = getattr(settings, 'WECHAT_APP_ID', '')
WECHAT_APP_SECRET = getattr(settings, 'WECHAT_APP_SECRET', '')
WECHAT_REDIRECT_URI = getattr(settings, 'WECHAT_REDIRECT_URI', '')


def wechat_login(request):
    """
    微信登录入口
    
    跳转到微信授权页面
    """
    if not WECHAT_APP_ID:
        return JsonResponse({
            'code': 503,
            'message': '微信登录功能暂未开放，请使用账号密码登录'
        })
    
    # 生成 state 参数用于防止 CSRF
    state = hashlib.md5(f"{time.time()}{request.session.session_key}".encode()).hexdigest()
    request.session['wechat_state'] = state
    
    # 构建微信授权 URL
    params = {
        'appid': WECHAT_APP_ID,
        'redirect_uri': WECHAT_REDIRECT_URI,
        'response_type': 'code',
        'scope': 'snsapi_userinfo',  # 获取用户信息
        'state': state,
    }
    
    auth_url = f"https://open.weixin.qq.com/connect/qrconnect?{urlencode(params)}#wechat_redirect"
    
    return redirect(auth_url)


def wechat_callback(request):
    """
    微信登录回调
    
    处理微信授权后的回调，完成登录
    """
    if not WECHAT_APP_ID:
        return JsonResponse({
            'code': 503,
            'message': '微信登录功能暂未开放'
        })
    
    code = request.GET.get('code')
    state = request.GET.get('state')
    
    # 验证 state
    if state != request.session.get('wechat_state'):
        return JsonResponse({
            'code': 400,
            'message': '请求无效，请重新登录'
        })
    
    if not code:
        return JsonResponse({
            'code': 400,
            'message': '授权失败，请重试'
        })
    
    # TODO: 服务器上线后实现
    # 1. 用 code 换取 access_token
    # access_token_url = f"https://api.weixin.qq.com/sns/oauth2/access_token?appid={WECHAT_APP_ID}&secret={WECHAT_APP_SECRET}&code={code}&grant_type=authorization_code"
    # response = requests.get(access_token_url)
    # data = response.json()
    # openid = data['openid']
    # access_token = data['access_token']
    
    # 2. 用 access_token 获取用户信息
    # userinfo_url = f"https://api.weixin.qq.com/sns/userinfo?access_token={access_token}&openid={openid}&lang=zh_CN"
    # userinfo = requests.get(userinfo_url).json()
    
    # 3. 查找或创建用户
    # user = get_or_create_user_by_wechat(openid, userinfo)
    
    # 4. 登录
    # login(request, user)
    
    # 预留：返回提示信息
    return JsonResponse({
        'code': 503,
        'message': '微信登录功能正在开发中，敬请期待！',
        'hint': '请使用账号密码登录'
    })


def get_or_create_user_by_wechat(openid: str, userinfo: dict) -> User:
    """
    根据微信 openid 查找或创建用户
    
    Args:
        openid: 微信用户唯一标识
        userinfo: 微信用户信息
        
    Returns:
        User 对象
    """
    # 尝试查找已绑定的用户
    try:
        profile = UserProfile.objects.get(wechat_openid=openid)
        return profile.user
    except UserProfile.DoesNotExist:
        pass
    
    # 创建新用户
    nickname = userinfo.get('nickname', f'微信用户_{openid[:8]}')
    # 确保用户名唯一
    base_username = nickname
    username = base_username
    counter = 1
    while User.objects.filter(username=username).exists():
        username = f"{base_username}_{counter}"
        counter += 1
    
    user = User.objects.create_user(
        username=username,
        password=None,  # 微信登录用户无密码
    )
    
    # 创建用户画像并绑定微信
    profile, _ = UserProfile.objects.get_or_create(user=user)
    profile.wechat_openid = openid
    profile.save(update_fields=['wechat_openid'])
    
    return user


def bind_wechat(request):
    """
    绑定微信账号（已登录用户）
    
    允许已有账号的用户绑定微信，方便后续微信登录
    """
    if not request.user.is_authenticated:
        return JsonResponse({
            'code': 401,
            'message': '请先登录'
        })
    
    if not WECHAT_APP_ID:
        return JsonResponse({
            'code': 503,
            'message': '微信绑定功能暂未开放'
        })
    
    # 生成绑定专用的 state
    state = f"bind_{hashlib.md5(f'{time.time()}{request.user.id}'.encode()).hexdigest()}"
    request.session['wechat_bind_state'] = state
    request.session['wechat_bind_user_id'] = request.user.id
    
    # 构建授权 URL
    params = {
        'appid': WECHAT_APP_ID,
        'redirect_uri': WECHAT_REDIRECT_URI.replace('/callback/', '/bindcallback/'),
        'response_type': 'code',
        'scope': 'snsapi_userinfo',
        'state': state,
    }
    
    auth_url = f"https://open.weixin.qq.com/connect/qrconnect?{urlencode(params)}#wechat_redirect"
    
    return redirect(auth_url)


def unbind_wechat(request):
    """
    解绑微信账号
    """
    if not request.user.is_authenticated:
        return JsonResponse({
            'code': 401,
            'message': '请先登录'
        })
    
    try:
        profile = request.user.profile
        if profile.wechat_openid:
            profile.wechat_openid = None
            profile.save(update_fields=['wechat_openid'])
            return JsonResponse({
                'code': 200,
                'message': '微信账号已解绑'
            })
        else:
            return JsonResponse({
                'code': 400,
                'message': '您尚未绑定微信账号'
            })
    except UserProfile.DoesNotExist:
        return JsonResponse({
            'code': 400,
            'message': '用户信息不存在'
        })
