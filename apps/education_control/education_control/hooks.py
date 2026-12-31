app_name = "education_control"
app_title = "Education Control"
app_publisher = "Education Platform Team"
app_description = "Central multi-school education administration"
app_email = "maintainers@example.invalid"
app_license = "GPL-3.0-or-later"

after_install = "education_control.setup.after_install"
after_migrate = "education_control.setup.after_migrate"

permission_query_conditions = {
    "Education Attendance": "education_control.permissions.education_attendance_query",
    "Education Enrollment": "education_control.permissions.education_enrollment_query",
    "Education Student": "education_control.permissions.education_student_query",
    "Education Section": "education_control.permissions.education_section_query",
    "Education School": "education_control.permissions.education_school_query",
    "Education School Stage": "education_control.permissions.education_school_stage_query",
    "Education School Grade": "education_control.permissions.education_school_grade_query",
}

has_permission = {
    "Education Attendance": "education_control.permissions.has_school_scope_permission",
    "Education Enrollment": "education_control.permissions.has_school_scope_permission",
    "Education Student": "education_control.permissions.has_school_scope_permission",
    "Education Section": "education_control.permissions.has_school_scope_permission",
    "Education School": "education_control.permissions.has_school_record_permission",
    "Education School Stage": "education_control.permissions.has_school_scope_permission",
    "Education School Grade": "education_control.permissions.has_school_scope_permission",
}

doc_events = {
    "Education Attendance": {
        "validate": "education_control.permissions.validate_school_scope",
    },
    "Education Enrollment": {
        "validate": "education_control.permissions.validate_school_scope",
    },
    "Education Student": {
        "validate": "education_control.permissions.validate_school_scope",
    },
    "Education Section": {
        "validate": "education_control.permissions.validate_school_scope",
    },
    "Education School Stage": {
        "before_insert": "education_control.permissions.validate_school_scope",
        "validate": "education_control.permissions.validate_school_scope",
    },
    "Education School Grade": {
        "before_insert": "education_control.permissions.validate_school_scope",
        "validate": "education_control.permissions.validate_school_scope",
    },
    "User": {
        "validate": "education_control.permissions.validate_user_school_assignment",
    },
}
