import frappe
from frappe.model.document import Document

class EducationSchoolGrade(Document):
    def validate(self):
        grade_stage = frappe.db.get_value("Education Grade", self.grade, "stage")
        if not grade_stage or grade_stage != self.stage:
            frappe.throw("The selected grade does not belong to the selected stage.")
        if not frappe.db.exists("Education School Stage", {"school": self.school, "stage": self.stage, "enabled": 1}):
            frappe.throw("The school must enable this stage before selecting its grades.")
        if not frappe.db.get_value("Education Grade", self.grade, "enabled"):
            frappe.throw("A disabled central grade cannot be assigned to a school.")
