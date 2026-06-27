import csv
from datetime import datetime

# 1. GS-Only Rotation (0 = Monday ... 6 = Sunday)
WEEKLY_ROTATION = {
    0: ["GS1", "GS2"],                     # Monday
    1: ["GS4"],                            # Tuesday
    2: ["GS3", "GS1"],                     # Wednesday
    3: ["GS2", "GS4"],                     # Thursday
    4: ["GS1", "GS3"],                     # Friday
    5: ["GS4"],                            # Saturday
    6: ["GS1", "GS2"]                      # Sunday
}

def main():
    print("==================================================")
    print("📚   WELCOME TO YOUR UPSC HIGH-INTENSITY TRACKER   ")
    print("==================================================")

    # Get today's scheduled target subject list
    today_weekday = datetime.now().weekday()
    today_targets = get_scheduled_subjects(today_weekday)
    touched_modules_today = set()

    print("🗓️  TODAY'S REGIMEN COMPULSORY CHECKLIST:")
    for subject in today_targets:
        print(f" 🔹 {subject}")
    print("--------------------------------------------------")
    print("Let's log your updates for today's required slots:\n")

    # Force logging for each assigned subject of the day
    for subject in today_targets:
        print(f"▶️ Current Focus: Slot matching [{subject.upper()}]")

        # Inner loop for verification
       # Inner loop for flexible verification
        while True:
            user_topic = input(f"   Enter the micro-topic handled for {subject}: ")
            clean_topic = sanitize_topic_input(user_topic)

            # Find which paper this topic actually belongs to
            found_subject = verify_topic_exists("syllabus.csv", clean_topic)

            if found_subject is None:
                print("   ❌ Keyword not found anywhere in syllabus.csv. Check spelling!")
                print("--------------------------------------------------")
                continue

            # If it matches today's slot perfectly, pass right through!
            if found_subject == subject.upper():
                print(f"   ✅ Verified: [{clean_topic}] matches your current {subject} slot.")
                break

            # ⚠️ SOFT BYPASS BOUNDARY TRIGGERED
            else:
                print(f"\n   ⚠️  CAUTION: This topic belongs to {found_subject}.")
                print(f"      Today's current target focus slot is: {subject.upper()}")

                bypass = input("      Record study session anyway? (yes/no): ").strip().lower()
                if bypass in ["yes", "y"]:
                    print(f"   🚀 Overridden. Logging [{clean_topic}] under its native {found_subject} records.")
                    subject = found_subject # Dynamically redirects the log file entry to the right paper!
                    break
                else:
                    print("   Let's try again with a topic matching today's slot.")
                    print("--------------------------------------------------")
        # Automatically fetch the module name from your beautiful CSV format
        module_name = "General"
        with open("syllabus.csv", mode="r", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                if row["micro_topic"].lower() == clean_topic.lower():
                    module_name = row["module"]
                    break

        # Check if they already hit full Level 3 mastery in the past
        if check_mastery_completed("study_log.csv", clean_topic):
            print("\n   ⚠️  HOLD UP: You have already Read, Recalled, and Summarized this topic!")
            confirm = input("   Do you really want to log another session for it? (yes/no): ").strip().lower()

            if confirm not in ["yes", "y"]:
                print(f"   Skipping slot for [{clean_topic}]. Let's keep moving forward!")
                print("--------------------------------------------------")
                continue  # Jumps completely out of this topic and moves to the next subject slot!

        # Get execution depth metadata
        while True:
            print("\n   How far did you progress with this topic today?")
            print("   1. Just Read it (Core Coverage)")
            print("   2. Read AND actively Recalled it")
            print("   3. Completed all Three: Read, Recalled, AND Summarized it into 1 page!")

            type_choice = input("   Choose Level (1/2/3): ").strip()
            if type_choice in ["1", "2", "3"]:
                break
            else:
                print("   ❌ Invalid choice! Please enter exactly 1, 2, or 3.")
                print("--------------------------------------------------")

        type_mapping = {"1": "Read", "2": "Read+Recall", "3": "Read+Recall+Summary"}
        study_type = type_mapping[type_choice]

        while True:
            duration_input = input("   Enter session duration in minutes: ").strip()
            try:
                duration = int(duration_input)
                break
            except ValueError:
                print("   ❌ Please enter a valid number of minutes (e.g., 45).")

        # Stamp everything into history records
        today_str = datetime.now().strftime("%Y-%m-%d")
        success = log_study_session("study_log.csv", today_str, subject.upper(), module_name, clean_topic, study_type, duration)

        if success:
            print(f"   🎉 Stamped: {subject} -> [{clean_topic}] logged successfully.")
            touched_modules_today.add(module_name)
        print("--------------------------------------------------")

    print("\n==================================================")
    print("📊   TODAY'S TRACKED MODULES PROGRESS REPORT      ")
    print("==================================================")

    if not touched_modules_today:
        print("   No sessions were saved to history today.")
    else:
        for mod in touched_modules_today:
            mastered, total = calculate_module_mastery("syllabus.csv", "study_log.csv", mod)
            percentage = (mastered / total) * 100 if total > 0 else 0

            print(f" 📂 Module: {mod.replace('_', ' ')}")
            print(f"    ↳ Level 3 Mastery: {mastered} / {total} topics complete ({percentage:.1f}%)")
            print("--------------------------------------------------")

    print("\n==================================================")
    print("🎉 EXCELLENT WORK! All target subject slots logged.")
    print("Daily metrics updated. Go get some rest!")
    print("==================================================")


# ====================================================================
# ENGINE CORE FUNCTIONS (Tested by Pytest)
# ====================================================================

def get_scheduled_subjects(weekday_int):
    """Returns the list of subjects assigned for that specific day index."""
    return WEEKLY_ROTATION.get(weekday_int, [])


def sanitize_topic_input(user_input):
    """Cleans up user string input into capitalized Pascal_Case with underscores."""
    return user_input.strip().replace(" ","_")

def verify_topic_exists(filename, topic_name):
    """Checks if a micro-topic exists and returns its target subject paper string, or None."""
    try:
        with open(filename, mode="r", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                if row["micro_topic"].lower() == topic_name.lower():
                    return row["subject"].upper()  # ◄ Returns "GS2", "GS1", etc.
        return None
    except FileNotFoundError:
        return None


def log_study_session(filename, date_str, subject, module, micro_topic, study_type, duration):
    """Appends data cleanly to our chronological dynamic activity tracker sheet."""
    try:
        duration = int(duration)
    except ValueError:
        return False

    fieldnames = ["date", "subject", "module", "micro_topic", "study_type", "duration_minutes"]
    try:
        with open(filename, mode="a", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            if file.tell() == 0:
                writer.writeheader()

            writer.writerow({
                "date": date_str,
                "subject": subject,
                "module": module,
                "micro_topic": micro_topic,
                "study_type": study_type,
                "duration_minutes": duration
            })
        return True
    except Exception:
        return False

def check_mastery_completed(filename, topic_name):
    """
    Scans the study log history to check if the topic has already
    been completed to the maximum level (Read+Recall+Summary).
    """
    try:
        with open(filename, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Case-blind check matching your low-friction design
                if row["micro_topic"].lower() == topic_name.lower():
                    if row["study_type"] == "Read+Recall+Summary":
                        return True
        return False
    except FileNotFoundError:
        # If the log file doesn't exist yet, no topics have been mastered
        return False

def calculate_module_mastery(syllabus_file, log_file, module_name):
    """
    Finds all unique micro-topics for a module in the syllabus,
    then counts how many of those have reached Level 3 in the study log.
    """
    # 1. Gather every single micro-topic that belongs to this module
    total_module_topics = set()
    try:
        with open(syllabus_file, mode="r", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                if row["module"].lower() == module_name.lower():
                    total_module_topics.add(row["micro_topic"].lower())
    except FileNotFoundError:
        return 0, 0

    if not total_module_topics:
        return 0, 0  # Safety fallback if module doesn't match anything

    # 2. Scan the study log to see which of THOSE specific topics are mastered
    mastered_in_module = set()
    try:
        with open(log_file, mode="r", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                topic_lower = row["micro_topic"].lower()
                if topic_lower in total_module_topics:
                    if row["study_type"] == "Read+Recall+Summary":
                        mastered_in_module.add(topic_lower)
    except FileNotFoundError:
        pass # If no log file exists yet, mastered count is simply 0

    return len(mastered_in_module), len(total_module_topics)


if __name__ == "__main__":
    main()
