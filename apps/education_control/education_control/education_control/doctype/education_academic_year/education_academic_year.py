import frappe
from frappe.model.document import Document

class EducationAcademicYear(Document):
    def validate(self):
        if self.start_date and self.end_date and self.start_date >= self.end_date:
            frappe.throw("The academic year end date must be after the start date.")
        if self.is_current:
            duplicates = frappe.get_all("Education Academic Year", filters={"is_current": 1, "name": ["!=", self.name or ""]}, pluck="name")
            if duplicates:
                frappe.throw("Only one academic year may be marked as current.")
