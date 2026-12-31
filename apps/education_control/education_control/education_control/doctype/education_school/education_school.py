import frappe
from frappe.model.document import Document

class EducationSchool(Document):
    def validate(self):
        self.school_code = (self.school_code or "").strip().upper()
        if not self.school_code:
            frappe.throw("School Code is required.")
        if not self.school_name:
            frappe.throw("School Name is required.")
