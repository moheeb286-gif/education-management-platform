import frappe
from frappe.model.document import Document

class EducationStage(Document):
    def validate(self):
        self.stage_code = (self.stage_code or "").strip().upper()
        if not self.stage_code or not self.stage_name:
            frappe.throw("Stage code and name are required.")
