from django.urls import path
from . import views
from .bulk_import import download_sample_csv, bulk_import, bulk_import_stream
from . import reports
# The five timetable views serve a Super Admin and a coordinator alike;
# scope and chrome are decided from the signed-in user, not the route.
# The routes themselves are still gated: these live under /super-admin/,
# so a coordinator reaching them is wrong even though the view would have
# scoped their data correctly anyway.
from django.contrib.auth.decorators import user_passes_test

from attendance import feedback_views
from coordinator import views as coordinator_views

superadmin_only = user_passes_test(views.is_superadmin)


urlpatterns = [
    
    path('dashboard/', views.dashboard, name='superadmin_dashboard'),
    path('reports/analytics/', reports.platform_analytics, name='platform_analytics'),
    path('onboard-school/', views.onboard_school, name='onboard_school'),
    path('schools/', views.school_list, name='school_list'),
    path('school/<int:school_id>/', views.view_school, name='view_school'),
    path('school/<int:school_id>/edit/', views.edit_school, name='edit_school'),
    path('school/<int:school_id>/delete/', views.delete_school, name='delete_school'),
    path('school-admins/', views.school_admin_list, name='school_admin_list'),
    path('school-admin/<int:admin_id>/', views.view_school_admin, name='view_school_admin'),
    path('school-admin/<int:admin_id>/edit/', views.edit_school_admin, name='edit_school_admin'),
    path('school-admin/<int:admin_id>/delete/', views.delete_school_admin, name='delete_school_admin'),
    path('onboard-school-admin/', views.onboard_school_admin, name='onboard_school_admin'),
    path('onboard-student/', views.onboard_student, name='onboard_student'),
    path('students/', views.student_list, name='student_list'),
    path('student/<int:student_id>/', views.view_student, name='view_student'),
    path('student/<int:student_id>/edit/', views.edit_student, name='edit_student'),
    path('student/<int:student_id>/delete/', views.delete_student, name='delete_student'),
    path('onboard-teacher/', views.onboard_teacher, name='onboard_teacher'),
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('teacher/<int:teacher_id>/', views.view_teacher, name='view_teacher'),
    path('teacher/<int:teacher_id>/edit/', views.edit_teacher, name='edit_teacher'),
    path('teacher/<int:teacher_id>/delete/', views.delete_teacher, name='delete_teacher'),
    path('onboard-parent/', views.onboard_parent, name='onboard_parent'),
    path('onboard-coordinator/', views.onboard_coordinator, name='onboard_coordinator'),
    path('coordinators/', views.coordinator_list, name='coordinator_list'),
    path('coordinator/<int:coordinator_id>/', views.view_coordinator, name='view_coordinator'),
    path('coordinator/<int:coordinator_id>/edit/', views.edit_coordinator, name='edit_coordinator'),
    path('coordinator/<int:coordinator_id>/delete/', views.delete_coordinator, name='delete_coordinator'),
    path('parents/', views.parent_list, name='parent_list'),
    path('parent/<int:parent_id>/', views.view_parent, name='view_parent'),
    path('parent/<int:parent_id>/edit/', views.edit_parent, name='edit_parent'),
    path('parent/<int:parent_id>/delete/', views.delete_parent, name='delete_parent'),
    # Class Management URLs
    path('classes/', views.class_list, name='class_list'),
    path('add-class/', views.add_class, name='add_class'),

    # Session feedback the coaches write. Same two views for both roles;
    # scope and chrome come from the signed-in user, not the route.
    path('session-feedback/', superadmin_only(feedback_views.session_feedback_list),
         name='superadmin_session_feedback_list'),
    path('session-feedback/daily/<int:pk>/',
         superadmin_only(feedback_views.daily_feedback_detail),
         name='superadmin_session_feedback_daily_detail'),
    path('session-feedback/weekly/<int:pk>/',
         superadmin_only(feedback_views.weekly_feedback_detail),
         name='superadmin_session_feedback_weekly_detail'),

    path('timetable/', superadmin_only(coordinator_views.timetable_list),
         name='superadmin_timetable_list'),
    path('timetable/upload/', superadmin_only(coordinator_views.timetable_upload),
         name='superadmin_timetable_upload'),
    path('timetable/<int:pk>/', superadmin_only(coordinator_views.timetable_detail),
         name='superadmin_timetable_detail'),
    path('timetable/<int:pk>/edit/', superadmin_only(coordinator_views.timetable_edit),
         name='superadmin_timetable_edit'),
    path('timetable/<int:pk>/delete/', superadmin_only(coordinator_views.timetable_delete),
         name='superadmin_timetable_delete'),
    path('class/<int:class_id>/edit/', views.edit_class, name='edit_class'),
    path('class/<int:class_id>/delete/', views.delete_class, name='delete_class'),
    # Lesson Management URLs
    path('lessons/', views.lesson_list, name='lesson_list'),
    path('add-lesson/', views.add_lesson, name='add_lesson'),
    path('lesson/<int:lesson_id>/', views.view_lesson, name='view_lesson'),
    path('lesson/<int:lesson_id>/edit/', views.edit_lesson, name='edit_lesson'),
    path('lesson/<int:lesson_id>/delete/', views.delete_lesson, name='delete_lesson'),
    path('api/search-schools/', views.search_schools, name='search_schools'),
    path('profile/', views.profile, name='superadmin_profile'),
    path('profile/update/', views.profile_update, name='superadmin_profile_update'),
    path('change-password/', views.change_password, name='superadmin_change_password'),
    path('logout/', views.superadmin_logout, name='superadmin_logout'),
    path('test-messages/', views.test_messages, name='test_messages'),  # Remove in production
    # Bulk Upload / Manage Users
    path('bulk-upload/', views.bulk_upload_page, name='bulk_upload_page'),
    # Download onboarding credentials (Login ID + initial password) as CSV
    path('export-credentials/', views.export_credentials, name='export_credentials'),
    # Bulk Import URLs
    path('bulk-import/<str:role>/sample-csv/', download_sample_csv, name='download_sample_csv'),
    path('bulk-import/<str:role>/upload/', bulk_import, name='bulk_import'),
    path('bulk-import/<str:role>/upload-stream/', bulk_import_stream, name='bulk_import_stream'),
    # Skill Passport
    path('skill-passport/learning-pillars/', views.learning_pillars, name='learning_pillars'),
    path('skill-passport/profiles-competencies/', views.profiles_competencies, name='profiles_competencies'),
    path('skill-passport/project-assessment/', views.project_assessment, name='project_assessment'),
    path('skill-passport/custom-framework/', views.custom_framework, name='custom_framework'),
    path('skill-passport/manage-frameworks/', views.manage_frameworks, name='manage_frameworks'),
    # The written feedback the project report shows (Phase 2, slide 48).
    path('skill-passport/report-descriptors/', views.report_descriptors, name='report_descriptors'),
    # ESL Products
    path('esl-products/', views.esl_products, name='esl_products'),
    path('esl-products/add/', views.esl_product_add, name='esl_product_add'),
    path('esl-products/<int:product_id>/edit/', views.esl_product_edit, name='esl_product_edit'),
    path('esl-products/<int:product_id>/delete/', views.esl_product_delete, name='esl_product_delete'),
    # Announcements
    path('announcements/', views.announcements_list, name='announcements_list'),
    path('announcements/add/', views.announcement_add, name='announcement_add'),
    path('announcements/<int:ann_id>/edit/', views.announcement_edit, name='announcement_edit'),
    path('announcements/<int:ann_id>/delete/', views.announcement_delete, name='announcement_delete'),
    path('api/schools-by-product/', views.api_schools_by_product, name='api_schools_by_product'),
    # Editable Rubric Grid
    path('api/rubric-grid/<int:assessment_id>/', views.api_rubric_grid, name='api_rubric_grid'),
    path('api/save-rubric-grid/', views.api_save_rubric_grid, name='api_save_rubric_grid'),
]