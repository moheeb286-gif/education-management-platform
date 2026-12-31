app_name = "education_control"
app_title = "Education Control"
app_publisher = "Education Platform Team"
app_description = "Central multi-school education administration"
app_email = "maintainers@example.invalid"
app_license = "GPL-3.0-or-later"

after_install = "education_control.setup.after_install"
after_migrate = "education_control.setup.after_migrate"

permission_query_conditions = {
    "Education School": "education_control.permissions.education_school_query",
    "Education School Stage": "education_control.permissions.education_school_stage_query",
    "Education School Grade": "education_control.permissions.education_school_grade_query",
}

has_permission = {
    "Education School": "education_control.permissions.has_school_record_permission",
    "Education School Stage": "education_control.permissions.has_school_scope_permission",
    "Education School Grade": "education_control.permissions.has_school_scope_permission",
}

doc_events = {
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
