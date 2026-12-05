"""URLs for jobs, companies, and salaries."""
from django.urls import path

from jobs import views

app_name = "jobs"
urlpatterns = [
    path("", views.job_search, name="search"),
    path("companies/", views.company_index, name="company_index"),
    path("companies/<str:company_number>/", views.company_detail, name="company_detail"),
    path("salaries/", views.salary_index, name="salaries"),
]
