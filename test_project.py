import os
import pytest
from datetime import time
from project import sanitize_topic_input, get_scheduled_subjects, verify_topic_exists, log_study_session, check_mastery_completed, calculate_module_mastery



# 1. TESTING STRING SANITIZATION

def test_sanitize_topic_input():
    # Test removing outer whitespaces and converting to Pascal_Case with underscores
    assert sanitize_topic_input("  bhakti movement ") == "bhakti_movement"
    assert sanitize_topic_input("physical_branches") == "physical_branches"
    assert sanitize_topic_input("   polity basics   ") == "polity_basics"



# 2. TESTING WEEKLY ROTATION TIMETABLE

def test_get_scheduled_subjects():
    # Test Monday (0)
    assert get_scheduled_subjects(0) == ["GS1", "GS2"]
    # Test Wednesday (2)
    assert get_scheduled_subjects(2) == ["GS3", "GS1"]
    # Test Saturday (5)
    assert get_scheduled_subjects(5) == ["GS4"]
    # Test edge case / out-of-bounds integers
    assert get_scheduled_subjects(7) == []
    assert get_scheduled_subjects(-1) == []



# 3. TESTING SYLLABUS KEYWORD VERIFICATION

def test_verify_topic_exists():
    test_syllabus = "test_matrix_syllabus.csv"

    # Create a temporary mock syllabus file
    with open(test_syllabus, mode="w", encoding="utf-8") as f:
        f.write("subject,module,micro_topic,source\n")
        f.write("GS1,Indian_Culture,Bhakti_Movement,NCERT\n")


    try:
        # Assertions now look for the returned subject string!
        assert verify_topic_exists(test_syllabus, "Bhakti_Movement") == "GS1"
        assert verify_topic_exists(test_syllabus, "Wrong_Keyword") is None
    finally:
        # Always clean up files
        if os.path.exists(test_syllabus):
            os.remove(test_syllabus)



# 4. TESTING RECORDFILE LOGGING ENGINE

def test_log_study_session():
    test_log = "test_activity_log.csv"

    # Log a level 3 mastery entry
    result = log_study_session(
        test_log,
        "2026-06-24",
        "GS2",
        "Social Justice",
        "Health_Sector_Management",
        "Read+Recall+Summary",
        90
    )

    assert result is True

    # Test that bad duration strings (like text) are safely caught instead of crashing
    fail_result = log_study_session(
        test_log,
        "2026-06-24",
        "GS2",
        "Social Justice",
        "Health_Sector_Management",
        "Read",
        "ninety minutes"
    )
    assert fail_result is False

    # Read back the data to ensure correct headers and rows were stamped
    try:
        with open(test_log, mode="r", encoding="utf-8") as f:
            lines = f.readlines()
            assert "date,subject,module,micro_topic,study_type,duration_minutes\n" in lines[0]
            assert "2026-06-24,GS2,Social Justice,Health_Sector_Management,Read+Recall+Summary,90\n" in lines[1]
    finally:
        # Clean up files
        if os.path.exists(test_log):
            os.remove(test_log)

def test_check_mastery_completed():
    test_log = "test_check_mastery.csv"

    # Create a mock history log where one topic is mastered and one is just read
    with open(test_log, mode="w", encoding="utf-8") as f:
        f.write("date,subject,module,micro_topic,study_type,duration_minutes\n")
        f.write("2026-06-24,GS1,Freedom_Struggle,Swadeshi_Movement,Read,60\n")
        f.write("2026-06-25,GS1,Freedom_Struggle,Harappan_Civilisation,Read+Recall+Summary,90\n")

    try:
        # Swadeshi is only Level 1, so it should not trigger mastery true
        assert check_mastery_completed(test_log, "Swadeshi_Movement") is False

        # Harappan is fully synthesized, so it must return True
        assert check_mastery_completed(test_log, "Harappan_Civilisation") is True

        # Completely unlogged topic should be False
        assert check_mastery_completed(test_log, "Fake_Topic") is False
    finally:
        if os.path.exists(test_log):
            os.remove(test_log)


def test_calculate_module_mastery():
    test_syllabus = "test_mock_syllabus.csv"
    test_log = "test_mock_study_log.csv"

    # 1. Create a mock syllabus matching your 4-column GS setup
    with open(test_syllabus, mode="w", encoding="utf-8") as f:
        f.write("subject,module,micro_topic,source\n")
        f.write("GS1,Freedom_Struggle,Swadeshi_Movement,Bipan_Chandra\n")
        f.write("GS1,Freedom_Struggle,Quit_India_Movement,Bipan_Chandra\n")
        f.write("GS1,Freedom_Struggle,Home_Rule_League,Bipan_Chandra\n")
        f.write("GS4,Ethics_Core,Emotional_Intelligence,Lexicon\n") # Distractor row

    # 2. Create a mock study log history
    with open(test_log, mode="w", encoding="utf-8") as f:
        f.write("date,subject,module,micro_topic,study_type,duration_minutes\n")
        # Swadeshi is fully mastered (Level 3)
        f.write("2026-06-24,GS1,Freedom_Struggle,Swadeshi_Movement,Read+Recall+Summary,60\n")
        # Quit India is only read (Level 1)
        f.write("2026-06-25,GS1,Freedom_Struggle,Quit_India_Movement,Read,45\n")

    try:
        # Out of 3 Freedom_Struggle topics in the syllabus, only 1 hit Level 3 mastery.
        mastered, total = calculate_module_mastery(test_syllabus, test_log, "Freedom_Struggle")

        assert mastered == 1
        assert total == 3

        # Test a case-insensitive check (e.g., lowercase "freedom_struggle")
        mastered_lower, total_lower = calculate_module_mastery(test_syllabus, test_log, "freedom_struggle")
        assert mastered_lower == 1
        assert total_lower == 3

        # Test an untouched or fake module (should cleanly return 0, 0 without crashing)
        mastered_fake, total_fake = calculate_module_mastery(test_syllabus, test_log, "Fake_Module")
        assert mastered_fake == 0
        assert total_fake == 0

    finally:
        # Clean up temporary test files so your folder stays tidy
        if os.path.exists(test_syllabus):
            os.remove(test_syllabus)
        if os.path.exists(test_log):
            os.remove(test_log)
