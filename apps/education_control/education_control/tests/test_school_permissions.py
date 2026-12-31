"""Integration-test checklist for school isolation.

Run these tests in a disposable Frappe site after installing the app and creating
two test schools plus users assigned to each. They are intentionally marked as
integration tests because they require a live Frappe database and role fixtures.
"""
import unittest
import frappe
from frappe import PermissionError


class TestSchoolIsolation(unittest.TestCase):
    def test_school_admin_has_school_assignment(self):
        user = frappe.session.user
        if "School Administrator" in frappe.get_roles(user):
            self.assertTrue(frappe.db.get_value("User", user, "education_school"))

    def test_school_admin_cannot_read_other_school_stage_link(self):
        # Fixture setup must create a record for a different school.
        other = frappe.db.get_value("Education School Stage", {"school": ["!=", frappe.db.get_value("User", frappe.session.user, "education_school")]}, "name")
        if not other:
            self.skipTest("Create a second school's stage record in the test fixture.")
        with self.assertRaises(PermissionError):
            frappe.get_doc("Education School Stage", other).check_permission("read")

    def test_school_admin_cannot_read_other_school_grade_link(self):
        other = frappe.db.get_value("Education School Grade", {"school": ["!=", frappe.db.get_value("User", frappe.session.user, "education_school")]}, "name")
        if not other:
            self.skipTest("Create a second school's grade record in the test fixture.")
        with self.assertRaises(PermissionError):
            frappe.get_doc("Education School Grade", other).check_permission("read")
