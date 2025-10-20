"""UIL_Gossips URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from gossips import views

urlpatterns = [
    path('admin/', admin.site.urls),
    # Authentication
    path("signup/", views.signup_user, name="signup"),
    path("login/", views.login_user, name="login"),
    path("logout/", views.logout_user, name='logout'),

    # pages
    path("", views.gossips, name="gossips"),
    path('post/', views.post, name="post"),
    path('viewgossip/<int:gossip_pk>', views.view_gossip, name="viewgossip"),
    path('profile/<str:username>', views.profile, name="profile"),
    path('search/', views.search, name="search"),
    path('settings/', views.settings, name="settings"),
    path('comments/<int:gossip_pk>/', views.save_comments, name="save_comments"),
    path('reply/<int:comment_pk>/', views.save_reply, name="reply"),
    path('delete/<int:comment_pk>/', views.delete_comment, name="delete_comment"),
    path('delete-reply/<int:reply_pk>/', views.delete_reply, name="delete_reply"),
    path('mostviewed/', views.most_viewed, name="most_viewed"),
    path('password-change/', auth_views.PasswordChangeView.as_view(template_name="gossip/password_change.html"),
         name="password_change"),
    path('password-change-done/', auth_views.PasswordChangeDoneView.as_view(template_name=
                                                                            "gossip/password_change_done.html"), name=
         "password_change_done"),

    # password reset
    path("password-reset/", auth_views.PasswordResetView.as_view(template_name="gossip/password_reset.html"),
         name="password_reset"),
    path("password-reset/done/",
         auth_views.PasswordResetDoneView.as_view(template_name="gossip/password_reset_done.html")
         , name="password_reset_done"),
    path("password-reset-confirm/<uidb64>/<token>/",
         auth_views.PasswordResetConfirmView.as_view(template_name="gossip/password_reset_confirm.html"),
         name="password_reset_confirm"),
    path("password-reset-complete/",
         auth_views.PasswordResetCompleteView.as_view(template_name="gossip/password_reset_complete.html"),
         name="password_reset_complete"),

]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
