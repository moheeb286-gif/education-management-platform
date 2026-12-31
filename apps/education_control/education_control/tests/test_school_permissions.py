"""Two-school isolation tests. Run on a disposable site only:

    bench --site test.local run-tests --app education_control
"""
import frappe

try:  # Frappe v16
    from frappe.tests import IntegrationTestCase as TestCase
except ImportError:  # Frappe v15
    from frappe.tests.utils import FrappeTestCase as TestCase

STAGE, GRADE = "TEST-STAGE", "TEST-GRADE"
SCHOOL_A, SCHOOL_B = "TEST-A", "TEST-B"
USER_A, USER_B = "admin-a@test.invalid", "admin-b@test.invalid"


def ensure(doctype, name, **values):
    if not frappe.db.exists(doctype, name):
        frappe.get_doc({"doctype": doctype, **values}).insert(ignore_permissions=True)


class TestSchoolIsolation(TestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        ensure("Education Stage", STAGE, stage_code=STAGE, stage_name="Test stage")
        ensure("Education Grade", GRADE, grade_code=GRADE, grade_name="Test grade", stage=STAGE)
        self.links = {}
        for school, email in ((SCHOOL_A, USER_A), (SCHOOL_B, USER_B)):
            ensure("Education School", school, school_code=school, school_name=school)
            frappe.db.set_value("Education School", school, "status", "Active")
            ensure("User", email, email=email, first_name=school, send_welcome_email=0,
                   roles=[{"role": "School Administrator"}])
            frappe.db.set_value("User", email, "education_school", school)
            name = frappe.db.get_value("Education School Stage", {"school": school, "stage": STAGE})
            self.links[school] = name or frappe.get_doc(
                {"doctype": "Education School Stage", "school": school, "stage": STAGE}
            ).insert(ignore_permissions=True).name

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_list_shows_only_own_school(self):
        frappe.set_user(USER_A)
        self.assertEqual(frappe.get_list("Education School Stage", pluck="school"), [SCHOOL_A])
        self.assertEqual(frappe.get_list("Education School", pluck="name"), [SCHOOL_A])

    def test_cannot_read_other_school(self):
        frappe.set_user(USER_A)
        for doctype, name in (("Education School Stage", self.links[SCHOOL_B]),
                              ("Education School", SCHOOL_B)):
            with self.assertRaises(frappe.PermissionError):
                frappe.get_doc(doctype, name).check_permission("read")

    def test_cannot_take_over_other_school_record(self):
        frappe.set_user(USER_A)
        doc = frappe.get_doc("Education School Stage", self.links[SCHOOL_B])
        doc.school = SCHOOL_A
        with self.assertRaises((frappe.PermissionError, frappe.ValidationError)):
            doc.save()

    def test_cannot_change_own_school_assignment(self):
        frappe.set_user(USER_A)
        user = frappe.get_doc("User", USER_A)
        user.education_school = SCHOOL_B
        with self.assertRaises(frappe.PermissionError):
            user.save()

    def test_suspended_school_lists_nothing(self):
        frappe.db.set_value("Education School", SCHOOL_A, "status", "Suspended")
        frappe.set_user(USER_A)
        self.assertEqual(frappe.get_list("Education School Stage"), [])

    def test_duplicate_assignment_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            frappe.get_doc({"doctype": "Education School Stage", "school": SCHOOL_A,
                            "stage": STAGE}).insert()

    def make_student(self, school, code):
        return frappe.get_doc({"doctype": "Education Student", "school": school, "student_code": code,
                               "full_name": code, "gender": "Male"}).insert(ignore_permissions=True).name

    def make_section(self, school, capacity=40):
        ensure("Education Academic Year", "TEST-YEAR", year_code="TEST-YEAR", year_name="TEST-YEAR",
               start_date="2026-09-01", end_date="2027-06-30")
        if not frappe.db.exists("Education School Grade", {"school": school, "grade": GRADE}):
            frappe.get_doc({"doctype": "Education School Grade", "school": school, "stage": STAGE,
                            "grade": GRADE}).insert(ignore_permissions=True)
        return frappe.get_doc({"doctype": "Education Section", "school": school, "academic_year": "TEST-YEAR",
                               "grade": GRADE, "section_name": "A", "capacity": capacity}
                              ).insert(ignore_permissions=True).name

    def enroll(self, school, student, section):
        return frappe.get_doc({"doctype": "Education Enrollment", "school": school, "student": student,
                               "academic_year": "TEST-YEAR", "section": section}).insert()

    def test_students_are_isolated(self):
        other = self.make_student(SCHOOL_B, "S-B")
        frappe.set_user(USER_A)
        self.assertEqual(frappe.get_list("Education Student"), [])
        with self.assertRaises(frappe.PermissionError):
            frappe.get_doc("Education Student", other).check_permission("read")

    def test_cannot_enroll_other_school_student(self):
        other = self.make_student(SCHOOL_B, "S-B")
        section = self.make_section(SCHOOL_A)
        frappe.set_user(USER_A)
        with self.assertRaises(frappe.PermissionError):
            self.enroll(SCHOOL_A, other, section)

    def test_section_capacity(self):
        section = self.make_section(SCHOOL_A, capacity=1)
        self.enroll(SCHOOL_A, self.make_student(SCHOOL_A, "S-1"), section)
        with self.assertRaises(frappe.ValidationError):
            self.enroll(SCHOOL_A, self.make_student(SCHOOL_A, "S-2"), section)
