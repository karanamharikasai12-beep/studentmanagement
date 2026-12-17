from django.test import TestCase
from django.urls import reverse

from students.models import Student


class StudentListDashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = Student.objects.create(
            roll_number='S-101',
            student_name='Alex Morgan',
            age=20,
            gender='Other',
            department='Science',
            email='alex@example.com',
            phone='555-0101',
            marks=88,
        )
        Student.objects.create(
            roll_number='A-202',
            student_name='Jamie Lee',
            age=21,
            gender='Female',
            department='Arts',
            email='jamie@example.com',
            phone='555-0102',
            marks=72,
        )

    def test_dashboard_metrics_and_combined_filters(self):
        response = self.client.get(
            reverse('student_list'),
            {
                'department': 'Science',
                'gender': 'Other',
                'min_marks': '80',
                'max_marks': '90',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_students'], 2)
        self.assertEqual(response.context['department_count'], 2)
        self.assertEqual(response.context['average_marks'], 80)
        self.assertEqual(list(response.context['students']), [self.student])

    def test_invalid_marks_filter_shows_validation_error(self):
        response = self.client.get(
            reverse('student_list'),
            {'min_marks': '95', 'max_marks': '40'},
        )

        self.assertContains(response, 'Maximum marks must be at least minimum marks.')
        self.assertEqual(len(response.context['students']), 2)
