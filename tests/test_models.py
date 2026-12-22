"""Unit tests for Pydantic models."""

from cnd_client.models import (
    Contact,
    Dashboard,
    Entry,
    FileItem,
    FollowUpTool,
    Param,
    School,
    Student,
    Teacher,
)


def test_dashboard_model():
    data = {
        "nb_candidates": 150,
        "nb_teachers": 20,
        "nb_schools": 10,
        "nb_individuals": 80,
        "nb_duets": 15,
        "nb_groups": 12,
        "countNbCandidateMembership": 140,
        "countNbTeacherMembership": 18,
    }
    model = Dashboard.model_validate(data)
    assert model.nb_candidates == 150
    assert model.nb_teachers == 20
    assert model.count_nb_candidate_membership == 140
    assert model.count_nb_teacher_membership == 18


def test_student_model():
    data = {
        "id": 42,
        "lastName": "Dupont",
        "firstName": "Alice",
        "birthday": "2010-05-15",
        "schoolName": "Danse Academy",
        "cndPaid": True,
    }
    student = Student.model_validate(data)
    assert student.id == 42
    assert student.last_name == "Dupont"
    assert student.first_name == "Alice"
    assert student.school_name == "Danse Academy"
    assert student.cnd_paid is True


def test_teacher_model():
    data = {
        "id": 5,
        "lastName": "Martin",
        "firstName": "Claire",
        "email": "claire@danse.fr",
        "phoneNumber": "0601020304",
    }
    teacher = Teacher.model_validate(data)
    assert teacher.id == 5
    assert teacher.last_name == "Martin"
    assert teacher.email == "claire@danse.fr"


def test_school_model():
    data = {
        "id": 1,
        "name": "Ecole de Danse",
        "city": "Montpellier",
        "postalCode": "34000",
    }
    school = School.model_validate(data)
    assert school.id == 1
    assert school.name == "Ecole de Danse"
    assert school.city == "Montpellier"
    assert school.postal_code == "34000"


def test_entry_model():
    data = {
        "id": 101,
        "title": "Chorégraphie 2026",
        "styleName": "Classique",
        "categoryName": "Préparatoire",
        "isNational": True,
    }
    entry = Entry.model_validate(data)
    assert entry.id == 101
    assert entry.title == "Chorégraphie 2026"
    assert entry.style_name == "Classique"
    assert entry.is_national is True


def test_followup_tool_model():
    data = {
        "version": "2023.2",
        "name": "followUp",
        "majorVersion": 2023,
        "minorVersion": 2,
    }
    tool = FollowUpTool.model_validate(data)
    assert tool.version == "2023.2"
    assert tool.major_version == 2023
    assert tool.minor_version == 2
