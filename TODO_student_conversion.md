# Employee Attendance System Conversion Plan

## Database Models

- [ ] Update models.py: Change Student class to Employee class
- [ ] Update Attendance model: Change student_id to employee_id, update relationships

## Backend (app.py)

- [ ] Change all API routes: /add_student → /add_employee, /students → /employees, /student/<id> → /employee/<id>
- [ ] Update all variable names: student → employee
- [ ] Update comments and error messages
- [ ] Update startup messages and endpoint documentation

## Face Recognition Module

- [ ] Update face_recognition_module.py: Change student references to employee

## Frontend HTML Files

- [ ] Update add_student.html → add_employee.html (rename file and content)
- [ ] Update all HTML files: Change "Student" to "Employee" in UI text
- [ ] Update navigation links and buttons
- [ ] Update form labels and placeholders
- [x] Update statistics.html: Change student statistics to employee statistics

## Documentation and Config

- [ ] Update SETUP.md: Change API documentation
- [ ] Update TODO.md: Update any student references
- [ ] Update other documentation files

## Data Population Scripts

- [ ] Update populate_sample_data.py: Change student references to employee

## Testing

- [ ] Test all functionality after changes
- [ ] Verify database migration works
- [ ] Check API endpoints work correctly
