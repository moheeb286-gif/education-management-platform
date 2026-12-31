import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today

from education_control.rules import require_same_school, require_unchanged, require_unique


class EducationAttendance(Document):
    def validate(self):
        require_unchanged(self, "school", "enrollment", "date")
        require_same_school(self, "Education Enrollment", self.enrollment)
        if frappe.db.get_value("Education Enrollment", self.enrollment, "status") != "Active":
            frappe.throw("The enrollment is not active.")
        if getdate(self.date) > getdate(today()):
            frappe.throw("Attendance cannot be recorded for a future date.")
        require_unique(self, "enrollment", "date")


def on_doctype_update():
    frappe.db.add_unique("Education Attendance", ["enrollment", "date"])
