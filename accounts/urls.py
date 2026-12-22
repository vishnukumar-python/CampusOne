from django.urls import path
from . import views


app_name = 'accounts'


urlpatterns = [

    path(
        'signup/',
        views.signup_view,
        name='signup'
    ),

    path(
        'login/',
        views.login_view,
        name='login'
    ),

    path(
        'logout/',
        views.logout_view,
        name='logout'
    ),
    path(
    'dashboard/',
    views.dashboard_view,
    name='dashboard'
),
path(
        "submission/<int:submission_id>/review/",
        views.review_submission,
        name="review_submission",
    ),


]