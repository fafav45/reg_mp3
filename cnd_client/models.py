"""Pydantic data models for the CND REST API."""

from datetime import date, datetime
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, ConfigDict, Field


class BaseModelFlexible(BaseModel):
    """Base model allowing extra attributes and flexible parsing."""

    model_config = ConfigDict(
        extra="allow",
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )


class APIHeader(BaseModelFlexible):
    object_type: Optional[str] = Field(default=None, alias="objectType")
    status_code: Optional[int] = Field(default=None, alias="statusCode")
    status_message: Optional[str] = Field(default=None, alias="statusMessage")


class APIError(BaseModelFlexible):
    type: Optional[str] = None
    description: Optional[str] = None


class APICommon(BaseModelFlexible):
    method: Optional[str] = None
    id: Optional[Union[str, int]] = None
    value: Optional[Any] = None
    count: Optional[int] = None
    type: Optional[str] = None


class Dashboard(BaseModelFlexible):
    """Dashboard statistics and indicators."""

    nb_candidates: Optional[int] = Field(default=None, alias="nb_candidates")
    nb_teachers: Optional[int] = Field(default=None, alias="nb_teachers")
    nb_individuals: Optional[int] = Field(default=None, alias="nb_individuals")
    nb_duets: Optional[int] = Field(default=None, alias="nb_duets")
    nb_groups: Optional[int] = Field(default=None, alias="nb_groups")
    nb_total_groups: Optional[int] = Field(default=None, alias="nb_total_groups")
    nb_schools: Optional[int] = Field(default=None, alias="nb_schools")
    count_nb_candidate_membership: Optional[int] = Field(default=None, alias="countNbCandidateMembership")
    count_nb_teacher_membership: Optional[int] = Field(default=None, alias="countNbTeacherMembership")


class Contact(BaseModelFlexible):
    """Contact representation."""

    id_ecole: Optional[Union[str, int]] = Field(default=None, alias="id_ecole")
    last_name: Optional[str] = Field(default=None, alias="lastName")
    first_name: Optional[str] = Field(default=None, alias="firstName")
    phone_number: Optional[str] = Field(default=None, alias="phoneNumber")
    teacher_email: Optional[str] = Field(default=None, alias="teacherEmail")
    school_name: Optional[str] = Field(default=None, alias="schoolName")
    school_email: Optional[str] = Field(default=None, alias="schoolEmail")
    city: Optional[str] = Field(default=None, alias="city")


class School(BaseModelFlexible):
    """School representation."""

    id: Optional[Union[str, int]] = None
    name: Optional[str] = None
    address: Optional[str] = None
    additional_address: Optional[str] = Field(default=None, alias="additionalAddress")
    city: Optional[str] = None
    postal_code: Optional[str] = Field(default=None, alias="postalCode")
    email: Optional[str] = None
    readonly: Optional[Union[bool, int, str]] = None
    validation_date: Optional[Union[str, datetime, date]] = Field(default=None, alias="validationDate")
    last_connection_date: Optional[Union[str, datetime, date]] = Field(default=None, alias="lastConnectionDate")
    user_name: Optional[str] = Field(default=None, alias="userName")
    count: Optional[int] = None


class Teacher(BaseModelFlexible):
    """Danse teacher representation."""

    id: Optional[Union[str, int]] = None
    last_name: Optional[str] = Field(default=None, alias="lastName")
    first_name: Optional[str] = Field(default=None, alias="firstName")
    phone_number: Optional[str] = Field(default=None, alias="phoneNumber")
    email: Optional[str] = None
    school_id: Optional[Union[str, int]] = Field(default=None, alias="school_id")
    school_name: Optional[str] = Field(default=None, alias="schoolName")
    cnd_paid: Optional[Union[bool, int, str]] = Field(default=None, alias="cndPaid")
    cnd_member: Optional[Union[bool, int, str]] = Field(default=None, alias="cndMember")
    digital_print: Optional[Union[bool, int, str]] = Field(default=None, alias="digitalPrint")
    nb_files: Optional[int] = Field(default=None, alias="nbFiles")
    edit_date: Optional[Union[str, datetime, date]] = Field(default=None, alias="editDate")
    sent_card: Optional[Union[bool, int, str]] = Field(default=None, alias="sentCard")
    validated_photo: Optional[Union[bool, int, str]] = Field(default=None, alias="validatedPhoto")
    validated_birthday: Optional[Union[bool, int, str]] = Field(default=None, alias="validatedBirthday")
    comment: Optional[str] = None
    already_paid: Optional[Union[bool, int, str]] = Field(default=None, alias="alreadyPaid")
    photo_name: Optional[str] = Field(default=None, alias="photoName")
    cni_name: Optional[str] = Field(default=None, alias="cniName")
    photo_id: Optional[Union[str, int]] = Field(default=None, alias="photo_id")
    cni_id: Optional[Union[str, int]] = Field(default=None, alias="cni_id")


class Student(BaseModelFlexible):
    """Student representation."""

    id: Optional[Union[str, int]] = None
    last_name: Optional[str] = Field(default=None, alias="lastName")
    first_name: Optional[str] = Field(default=None, alias="firstName")
    birthday: Optional[Union[str, datetime, date]] = None
    age: Optional[Union[int, str]] = None
    address: Optional[str] = None
    additional_address: Optional[str] = Field(default=None, alias="additionalAddress")
    city: Optional[str] = None
    postal_code: Optional[str] = Field(default=None, alias="postalCode")
    email: Optional[str] = None
    phone_number1: Optional[str] = Field(default=None, alias="phoneNumber1")
    phone_number2: Optional[str] = Field(default=None, alias="phoneNumber2")
    genre: Optional[str] = None
    valid: Optional[Union[bool, int, str]] = None
    cnd_paid: Optional[Union[bool, int, str]] = Field(default=None, alias="cndPaid")
    ind_paid: Optional[Union[bool, int, str]] = Field(default=None, alias="indPaid")
    duo_paid: Optional[Union[bool, int, str]] = Field(default=None, alias="duoPaid")
    grp_paid: Optional[Union[bool, int, str]] = Field(default=None, alias="grpPaid")
    cnd_member: Optional[Union[bool, int, str]] = Field(default=None, alias="cndMember")
    digital_print: Optional[Union[bool, int, str]] = Field(default=None, alias="digitalPrint")
    school_id: Optional[Union[str, int]] = Field(default=None, alias="school_id")
    school_name: Optional[str] = Field(default=None, alias="schoolName")
    school_postal_code: Optional[str] = Field(default=None, alias="schoolPostalCode")
    validated_photo: Optional[Union[bool, int, str]] = Field(default=None, alias="validatedPhoto")
    cnd_board_member: Optional[Union[bool, int, str]] = Field(default=None, alias="cndBoardMember")
    edit_date: Optional[Union[str, datetime, date]] = Field(default=None, alias="editDate")
    minor_certificate: Optional[Union[bool, int, str]] = Field(default=None, alias="minorCertificate")
    major_certificate: Optional[Union[bool, int, str]] = Field(default=None, alias="majorCertificate")
    sent_card: Optional[Union[bool, int, str]] = Field(default=None, alias="sentCard")
    comment: Optional[str] = None
    nb_files: Optional[int] = Field(default=None, alias="nbFiles")
    nb_individuals: Optional[int] = Field(default=None, alias="nb_individuals")
    nb_duets: Optional[int] = Field(default=None, alias="nb_duets")
    nb_groups: Optional[int] = Field(default=None, alias="nb_groups")
    nb_entries: Optional[int] = Field(default=None, alias="nb_entries")
    already_paid: Optional[Union[bool, int, str]] = Field(default=None, alias="alreadyPaid")
    minor_certificate_name: Optional[str] = Field(default=None, alias="minorCertificateName")
    major_certificate_name: Optional[str] = Field(default=None, alias="majorCertificateName")
    minor_certificate_id: Optional[Union[str, int]] = Field(default=None, alias="minorCertificate_id")
    major_certificate_id: Optional[Union[str, int]] = Field(default=None, alias="majorCertificate_id")


class Entry(BaseModelFlexible):
    """Contest entry representation (individual, duet, or group)."""

    id: Optional[Union[str, int]] = None
    class_id: Optional[Union[str, int]] = Field(default=None, alias="class_id")
    style_id: Optional[Union[str, int]] = Field(default=None, alias="style_id")
    categorie_id: Optional[Union[str, int]] = Field(default=None, alias="categorie_id")
    track: Optional[Union[str, int]] = None
    duration: Optional[Union[str, int, float]] = None
    placement: Optional[Union[str, int]] = None
    school_id: Optional[Union[str, int]] = Field(default=None, alias="school_id")
    title: Optional[str] = None
    song: Optional[str] = None
    author: Optional[str] = None
    teacher_id: Optional[Union[str, int]] = Field(default=None, alias="teacher_id")
    is_national: Optional[Union[bool, int, str]] = Field(default=None, alias="isNational")
    received_mp3: Optional[Union[bool, int, str]] = Field(default=None, alias="receivedMP3")
    style_name: Optional[str] = Field(default=None, alias="styleName")
    division_name: Optional[str] = Field(default=None, alias="divisionName")
    category_name: Optional[str] = Field(default=None, alias="categoryName")
    teacher_last_name: Optional[str] = Field(default=None, alias="teacherLastName")
    teacher_first_name: Optional[str] = Field(default=None, alias="teacherFirstName")
    is_style_active: Optional[Union[bool, int, str]] = Field(default=None, alias="isStyleActive")
    type_id: Optional[Union[str, int]] = Field(default=None, alias="type_id")
    entry_type: Optional[str] = Field(default=None, alias="entryType")
    edit_date: Optional[Union[str, datetime, date]] = Field(default=None, alias="editDate")
    validated_mp3: Optional[Union[bool, int, str]] = Field(default=None, alias="validatedMP3")
    comment: Optional[str] = None
    nb_candidates: Optional[int] = Field(default=None, alias="nbCandidates")
    school_name: Optional[str] = Field(default=None, alias="schoolName")
    mp3_name: Optional[str] = Field(default=None, alias="mp3Name")
    mp3_id: Optional[Union[str, int]] = Field(default=None, alias="mp3_id")
    mp3_date: Optional[Union[str, datetime, date]] = Field(default=None, alias="mp3Date")


class Music(BaseModelFlexible):
    """Music entry representation."""

    id: Optional[Union[str, int]] = None
    title: Optional[str] = None
    song: Optional[str] = None
    duration: Optional[Union[str, int, float]] = None
    school_name: Optional[str] = Field(default=None, alias="schoolName")
    teacher_last_name: Optional[str] = Field(default=None, alias="teacherLastName")
    validated_mp3: Optional[Union[bool, int, str]] = Field(default=None, alias="validatedMP3")
    style_name: Optional[str] = Field(default=None, alias="styleName")
    category_name: Optional[str] = Field(default=None, alias="categoryName")
    comment: Optional[str] = None
    mp3_name: Optional[str] = Field(default=None, alias="mp3Name")
    mp3_id: Optional[Union[str, int]] = Field(default=None, alias="mp3_id")
    mp3_date: Optional[Union[str, datetime, date]] = Field(default=None, alias="mp3Date")


class FileItem(BaseModelFlexible):
    """File metadata representation."""

    id: Optional[Union[str, int]] = None
    school_id: Optional[Union[str, int]] = Field(default=None, alias="school_id")
    candidat_id: Optional[Union[str, int]] = Field(default=None, alias="candidat_id")
    teacher_id: Optional[Union[str, int]] = Field(default=None, alias="teacher_id")
    entry_id: Optional[Union[str, int]] = Field(default=None, alias="entry_id")
    uniq_id: Optional[str] = Field(default=None, alias="uniq_id")
    name: Optional[str] = None
    type: Optional[str] = None
    date: Optional[Union[str, datetime, date]] = None
    doc_type: Optional[str] = Field(default=None, alias="docType")
    md5: Optional[str] = None
    comment: Optional[str] = None


class Param(BaseModelFlexible):
    """Contest parameter representation."""

    param: Optional[str] = None
    valeur: Optional[Any] = None


class FollowUpTool(BaseModelFlexible):
    """Follow-up tool version information."""

    major_version: Optional[int] = Field(default=None, alias="majorVersion")
    minor_version: Optional[int] = Field(default=None, alias="minorVersion")
    version: Optional[str] = None
    name: Optional[str] = None
