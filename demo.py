import csv
import json
import re
from datetime import datetime , timedelta
from collections import defaultdict , Counter
import os

# STEP 1: READ INPUT FILES
# Reading registrations.csv
with open("registrations.csv", "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    registrations = list(reader)

# Reading hotels.json
with open("hotels.json", "r", encoding="utf-8") as file:
    hotels = json.load(file)


# STEP 2: ANALYSE REGISTRATIONS
print("\nREGISTRATION ANALYSIS")

# Total submissions
print("Total submissions:", len(registrations))

# Total columns
columns = list(registrations[0].keys())
print("Total columns:", len(columns))

# Display first five records
print("\nFirst five records:")
for attendee in registrations[:5]:
    print(attendee)


# STEP 3: CHECK MISSING VALUES
print("\nMISSING VALUES")

for column in columns:
    missing_count = 0
    for attendee in registrations:
        if attendee[column].strip() == "":
            missing_count += 1
    print(column, ":", missing_count)


# STEP 4: TICKET TYPE DISTRIBUTION
print("\nTICKET TYPE DISTRIBUTION")

ticket_counts = {}
for attendee in registrations:
    ticket = attendee["ticket_type"].strip()
    ticket_counts[ticket] = ticket_counts.get(ticket, 0) + 1

for ticket, count in ticket_counts.items():
    print(ticket, ":", count)


# STEP 5: ACCOMMODATION DISTRIBUTION
print("\n ACCOMMODATION DISTRIBUTION")

accommodation_counts = {}
for attendee in registrations:
    accommodation = attendee["accommodation_needed"].strip()
    accommodation_counts[accommodation] = accommodation_counts.get(accommodation, 0) + 1

for accommodation, count in accommodation_counts.items():
    print(accommodation, ":", count)


# STEP 6: REGISTRATION STATUS DISTRIBUTION
print("\nREGISTRATION STATUS")

status_counts = {}
for attendee in registrations:
    status = attendee["status"].strip()
    status_counts[status] = status_counts.get(status, 0) + 1

for status, count in status_counts.items():
    print(status, ":", count)


# STEP 7: IDENTIFY DUPLICATE REGISTRATION IDs
reg_ids = []
for attendee in registrations:
    reg_ids.append(attendee["reg_id"])

duplicate_reg_ids = len(reg_ids) - len(set(reg_ids))
print("\nDuplicate registration IDs:", duplicate_reg_ids)


# STEP 8: IDENTIFY REPEATED EMAIL ADDRESSES
emails = []
for attendee in registrations:
    email = attendee["email"].strip().lower()
    emails.append(email)

repeated_emails = len(emails) - len(set(emails))
print("Repeated email occurrences:", repeated_emails)


# STEP 9: ANALYSE HOTEL INVENTORY
print("\nHOTEL ANALYSIS")

# Event details
print("Event:", hotels["event"])

# Contract window
print("\nContract window:")

print("First check-in:",
      hotels["contract_window"]["first_check_in"])

print("Last check-out:",
      hotels["contract_window"]["last_check_out"])


# Hotel-wise inventory
for hotel in hotels["hotels"]:
    total_rooms = len(hotel["rooms"])
    accessible_rooms = 0

    for room in hotel["rooms"]:
        if room["accessible"] == True:
            accessible_rooms += 1


    print("\nHotel:", hotel["name"])
    print("Hotel ID:", hotel["hotel_id"])
    print("Venue hotel:", hotel["is_venue"])

    print("Distance from venue:",
          hotel["distance_to_venue_min"], "minutes")

    print("Total rooms:", total_rooms)

    print("Accessible rooms:", accessible_rooms)


# STEP 10: OVERFLOW HOTEL INFORMATION
print("\nOVERFLOW HOTEL")
print("Hotel name:", hotels["overflow"]["name"])
print("Hotel ID:", hotels["overflow"]["hotel_id"])

print("Distance from venue:",
      hotels["overflow"]["distance_to_venue_min"], "minutes")

print("Rate per room per night:",
      hotels["overflow"]["rate_inr_per_room_night"])


# Create a new list to store cleaned registrations
cleaned_registrations = []

# Store records requiring manual review
review_reasons = {}

# Store duplicate registrations
duplicate_email_groups = defaultdict(list)


# 1. EMAIL NORMALIZATION
def normalize_email(email):
    email = email.strip().lower()
    return email


# 2. ACCOMMODATION NORMALIZATION
def normalize_accommodation(value):
    value = value.strip().lower()

    yes_values = [
        "yes",
        "yes please",
        "y",
        "true"
    ]
    no_values = [
        "no",
        "n",
        "false",
        "not needed",
        "no, i live in panjim",
        "no - local"
    ]

    if value in yes_values:
        return "YES"
    elif value in no_values:
        return "NO"
    else:
        return None


# 3. TICKET TYPE NORMALIZATION
def normalize_ticket(ticket):
    ticket = ticket.strip().lower()

    if ticket in ["delegate", "delegate (early bird)"]:
        return "DELEGATE"
    elif ticket in [
        "speaker",
        "speaker (keynote)",
        "panel speaker"
    ]:
        return "SPEAKER"
    elif ticket in [
        "sponsor",
        "sponsor staff",
        "sponsor - gold"
    ]:
        return "SPONSOR"
    elif ticket == "student":
        return "STUDENT"
    else:
        return None


# 4. REGISTRATION STATUS NORMALIZATION
def normalize_status(status):
    status = status.strip().lower()

    if status == "confirmed":
        return "CONFIRMED"
    elif status in [
        "cancelled",
        "canceled",
        "cancelled - refund issued"
    ]:
        return "CANCELLED"
    else:
        return None


# 5. DATE PARSING
def parse_date(date_text):
    date_text = date_text.strip()

    # Handle empty dates
    if date_text == "":
        return None

    # Remove ordinal suffixes: 1st, 2nd, 3rd, 4th
    date_text = re.sub(
        r"(\d+)(st|nd|rd|th)",
        r"\1",
        date_text,
        flags=re.IGNORECASE
    )

    # Remove extra spaces
    date_text = " ".join(date_text.split())

    # Formats that already contain a year
    date_formats_with_year = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d %b %Y",
        "%d %B %Y"
    ]

    # Try formats that already have a year
    for date_format in date_formats_with_year:
        try:
            parsed_date = datetime.strptime(
                date_text,
                date_format
            )
            return parsed_date.strftime("%Y-%m-%d")

        except ValueError:
            continue

    # Formats without a year: add 2027 explicitly
    date_text_with_year = date_text + " 2027"

    date_formats_without_year = [
        "%d %b %Y",
        "%d %B %Y",
        "%b %d %Y",
        "%B %d %Y"
    ]

    for date_format in date_formats_without_year:
        try:
            parsed_date = datetime.strptime(
                date_text_with_year,
                date_format
            )
            return parsed_date.strftime("%Y-%m-%d")

        except ValueError:
            continue

    # Return None if the date cannot be understood
    return None

# 6. PARSE SUBMISSION TIMESTAMP
def parse_submission_timestamp(timestamp_text):
    timestamp_text = str(timestamp_text or "").strip()

    if not timestamp_text:
        return None

    timestamp_formats = [
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M",
        "%Y-%m-%dT%H:%M:%S",
        "%d/%m/%Y %H:%M",
        "%d-%m-%Y %H:%M"
    ]
    for timestamp_format in timestamp_formats:
        try:
            return datetime.strptime(
                timestamp_text,
                timestamp_format
            )
        except ValueError:
            continue

    return None


# 6. PROCESS EVERY REGISTRATION
for attendee in registrations:

    # Preserve original registration data
    cleaned = attendee.copy()

    reg_id = attendee["reg_id"]
    reasons = []

    # EMAIL
    email = normalize_email(attendee["email"])
    cleaned["email_normalized"] = email

    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if not re.match(email_pattern, email):
        reasons.append("Missing or invalid email")

    # ACCOMMODATION 
    accommodation = normalize_accommodation(
        attendee["accommodation_needed"]
    )

    cleaned["accommodation_normalized"] = accommodation

    if accommodation is None:
        reasons.append("Unknown accommodation value")

    # TICKET TYPE
    ticket = normalize_ticket(attendee["ticket_type"])

    cleaned["ticket_type_normalized"] = ticket

    if ticket is None:
        reasons.append("Unknown ticket type")

    # STATUS 
    status = normalize_status(attendee["status"])

    cleaned["status_normalized"] = status

    if status is None:
        reasons.append("Unknown registration status")

    #CHECK-IN DATE
    check_in = parse_date(attendee["check_in"])
    cleaned["check_in_normalized"] = check_in

    # CHECK-OUT DATE 
    check_out = parse_date(attendee["check_out"])
    cleaned["check_out_normalized"] = check_out

    # DATE VALIDATION 
    if attendee["check_in"].strip() and check_in is None:
        reasons.append("Invalid check-in date")

    elif accommodation == "YES" and check_in is None:
        reasons.append("Missing check-in date")

    if attendee["check_out"].strip() and check_out is None:
        reasons.append("Invalid check-out date")

    elif accommodation == "YES" and check_out is None:
        reasons.append("Missing check-out date")

    if check_in is not None and check_out is not None:

        check_in_date = datetime.strptime(
            check_in, "%Y-%m-%d"
        )
        check_out_date = datetime.strptime(
            check_out, "%Y-%m-%d"
        )

        if check_out_date <= check_in_date:
            reasons.append("Check-out must be after check-in")

    # DUPLICATE EMAIL DETECTION 
    if email and re.match(email_pattern, email):
        duplicate_email_groups[email].append(reg_id)

    # STORE REVIEW REASONS 
    if reasons:
        review_reasons[reg_id] = reasons

    # Store cleaned registration
    cleaned_registrations.append(cleaned)


# 7. IDENTIFY DUPLICATE REGISTRATIONS
duplicate_registrations = {}

for email, reg_ids in duplicate_email_groups.items():

    if len(reg_ids) > 1:
        duplicate_registrations[email] = reg_ids

        for reg_id in reg_ids:
            if reg_id not in review_reasons:
                review_reasons[reg_id] = []

            review_reasons[reg_id].append(
                "Possible duplicate registration: same email"
            )

# 8. RESOLVE DUPLICATE EMAIL REGISTRATIONS
# RULE: RETAIN THE LATEST SUBMISSION
# ============================================================

registrations_by_email = defaultdict(list)

# Group registrations by normalized email
for attendee in cleaned_registrations:

    email = attendee["email_normalized"]

    # Only group registrations with a valid email.
    # Invalid or blank emails remain individual records.
    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if email and re.match(email_pattern, email):
        registrations_by_email[email].append(attendee)


latest_registrations = []
superseded_registrations = []
manual_review_duplicate_groups = {}

# Track every registration that belongs to a duplicate group
duplicate_registration_ids = set()

for email, records in registrations_by_email.items():

    # A single registration for an email needs no comparison
    if len(records) == 1:
        latest_registrations.append(records[0])
        continue

    # Mark all registrations in this group
    for record in records:
        duplicate_registration_ids.add(record["reg_id"])

    # Parse submitted_at timestamps
    valid_timestamp_records = []
    invalid_timestamp_records = []

    for record in records:

        submitted_at = parse_submission_timestamp(
            record["submitted_at"]
        )

        if submitted_at is None:
            invalid_timestamp_records.append(record)
        else:
            valid_timestamp_records.append(
                (submitted_at, record)
            )

    # If any timestamp is invalid, do not choose a winner
    if invalid_timestamp_records:

        manual_review_duplicate_groups[email] = records

        for record in records:
            review_reasons.setdefault(
                record["reg_id"], []
            ).append(
                "Duplicate email group has missing or invalid submission timestamp"
            )

        continue

    # Sort by submission timestamp
    valid_timestamp_records.sort(
        key=lambda item: item[0]
    )

    timestamps = [
        item[0]
        for item in valid_timestamp_records
    ]

    # If any timestamps are tied, require manual review
    if len(timestamps) != len(set(timestamps)):

        manual_review_duplicate_groups[email] = records

        for record in records:
            review_reasons.setdefault(
                record["reg_id"], []
            ).append(
                "Duplicate email group has tied submission timestamps"
            )

        continue

    # Latest submission is the final record after sorting
    latest_record = valid_timestamp_records[-1][1]

    latest_registrations.append(latest_record)

    # All older records are superseded
    for timestamp, record in valid_timestamp_records[:-1]:

        superseded_registrations.append(record)


# Keep registrations with blank or missing emails as individual records
for attendee in cleaned_registrations:

    if not attendee["email_normalized"]:
        latest_registrations.append(attendee)


print("\n DUPLICATE RESOLUTION")

print(
    "Registrations retained:",
    len(latest_registrations)
)
print(
    "Older registrations superseded:",
    len(superseded_registrations)
)
print(
    "Duplicate groups requiring manual review:",
    len(manual_review_duplicate_groups)
)

print("\nSUPERSEDED REGISTRATIONS:")

for attendee in superseded_registrations:
    print(
        attendee["reg_id"],
        attendee["full_name"],
        attendee["email_normalized"]
    )

print("\nDUPLICATE GROUPS REQUIRING MANUAL REVIEW:")

for email, records in manual_review_duplicate_groups.items():

    print("\nEmail:", email)

    for record in records:
        print(
            record["reg_id"],
            record["full_name"],
            record["submitted_at"]
        )

# 8. GENERATE SUMMARY COUNTS
accommodation_counts = Counter(
    attendee["accommodation_normalized"]
    for attendee in cleaned_registrations
)
ticket_counts = Counter(
    attendee["ticket_type_normalized"]
    for attendee in cleaned_registrations
)
status_counts = Counter(
    attendee["status_normalized"]
    for attendee in cleaned_registrations
)


# 9. DISPLAY RESULTS
print("\n" + "=" * 55)
print("             ROOMBLOCK - DATA CLEANING")
print("=" * 55)

print(f"\nTotal registrations processed : {len(cleaned_registrations)}")


# ACCOMMODATION SUMMARY 
print("ACCOMMODATION SUMMARY")

for key, value in accommodation_counts.items():
    print(f"{key:<20} : {value}")

#TICKET SUMMARY
print("TICKET TYPE SUMMARY")

for key, value in ticket_counts.items():
    print(f"{key:<20} : {value}")

# STATUS SUMMARY 
print("REGISTRATION STATUS SUMMARY")

for key, value in status_counts.items():
    print(f"{key:<20} : {value}")

# DUPLICATE SUMMARY
print("DUPLICATE REGISTRATION SUMMARY")
print("Duplicate email groups       :", len(duplicate_registrations))

duplicate_record_count = sum(
    len(reg_ids)
    for reg_ids in duplicate_registrations.values()
)

print("Registrations involved        :", duplicate_record_count)
print("\nDUPLICATE EMAIL DETAILS:")

for email, reg_ids in duplicate_registrations.items():
    print(f"{email:<35} : {', '.join(reg_ids)}")

# MANUAL REVIEW SUMMARY
print("MANUAL REVIEW SUMMARY")
print("Total records requiring review:", len(review_reasons))
print("\nOTHER DATA ISSUES:")

other_issue_count = 0

for reg_id, reasons in review_reasons.items():

    other_reasons = [
        reason for reason in reasons
        if reason != "Possible duplicate registration: same email"
    ]

    if other_reasons:
        other_issue_count += 1
        print(f"{reg_id:<12} : {', '.join(other_reasons)}")

if other_issue_count == 0:
    print("No other issues found.")


#  IDENTIFY ELIGIBLE ACCOMMODATION GUESTS
eligible_attendees = []

# Contract accommodation window
earliest_checkin = datetime.strptime(
    "2027-02-03", "%Y-%m-%d"
)
latest_checkout = datetime.strptime(
    "2027-02-07", "%Y-%m-%d"
)

for attendee in latest_registrations:

    # 1. Registration must be confirmed
    if attendee["status_normalized"] != "CONFIRMED":
        continue

    # 2. Guest must require accommodation
    if attendee["accommodation_normalized"] != "YES":
        continue

    # 3. Ticket type must be recognized
    if attendee["ticket_type_normalized"] is None:
        continue

    # 4. Both dates must be valid
    if (
        attendee["check_in_normalized"] is None
        or attendee["check_out_normalized"] is None
    ):
        continue

    # 5. Convert dates into datetime objects
    check_in = datetime.strptime(
        attendee["check_in_normalized"], "%Y-%m-%d"
    )
    check_out = datetime.strptime(
        attendee["check_out_normalized"], "%Y-%m-%d"
    )

    # 6. Check contract window
    if check_in < earliest_checkin:
        continue
    if check_out > latest_checkout:
        continue

    # 7. Checkout must be after check-in
    if check_out <= check_in:
        continue

    # 8. Exclude records with substantive data problems.
    # A duplicate email warning alone is not sufficient
    # reason to exclude a registration here.

    serious_issues = [
        "Missing or invalid email",
        "Unknown accommodation value",
        "Unknown ticket type",
        "Unknown registration status",
        "Invalid check-in date",
        "Missing check-in date",
        "Invalid check-out date",
        "Missing check-out date",
        "Check-out must be after check-in"
    ]

    attendee_reasons = review_reasons.get(
        attendee["reg_id"], []
    )

    if any(reason in serious_issues for reason in attendee_reasons):
        continue
    eligible_attendees.append(attendee)

# EXCLUDE CONFIRMED TEST REGISTRATIONS
test_registration_ids = {
    "KTS-1022",
    "KTS-1023",
    "KTS-1111",
    "KTS-1219",
    "KTS-1285"
}
eligible_attendees = [
    attendee for attendee in eligible_attendees
    if attendee["reg_id"] not in test_registration_ids
]
print("Test registrations excluded:", len(test_registration_ids))


print("             ACCOMMODATION ELIGIBILITY")
print("Total eligible accommodation guests:", len(eligible_attendees))


# Accessibility required or not
def is_accessibility_required(attendee):

    accessibility_text = attendee.get("accessibility_needs", "").strip().lower()

    accessibility_keywords = [
         "crutches",
        "cannot do stairs",
        "limited mobility",
        "mobility impaired",
        "wheelchair",
        "roll-in shower",
        "accessible bathroom",
        "accessible room",
        "step-free",
        "step free"
    ]
    for keyword in accessibility_keywords:
        if keyword in accessibility_text:
            return True
        
    return False

print("\n ACCESSIBILITY VALUES")

accessibility_values = set()

for attendee in latest_registrations:
    value = attendee.get("accessibility_needs", "").strip()

    if value:
        accessibility_values.add(value)

accessible_count = 0

for attendee in eligible_attendees:

    if is_accessibility_required(attendee):
        accessible_count += 1

        print(
            attendee["reg_id"],
            attendee["full_name"],
            attendee["accessibility_needs"]
        )

print("\nTotal guests requiring accessible rooms:", accessible_count)

# CREATE ROOM INVENTORY
room_inventory = []

for hotel in hotels["hotels"]:

    for room in hotel["rooms"]:

        room_record = {
            "hotel_id": hotel["hotel_id"],
            "room_no": room["room_no"],
            "accessible": room["accessible"],
            "bookings": []
        }

        room_inventory.append(room_record)


print("\nSAMPLE ROOM STRUCTURE ")

for hotel in hotels["hotels"]:
    print("\nHotel:", hotel["hotel_id"])
    
    if hotel["rooms"]:
        print("First room:", hotel["rooms"][0])

    break

# CHECK ROOM AVAILABILITY
def is_room_available(room, check_in, check_out, needs_accessible=False):

    # Check accessibility requirement first
    if needs_accessible and not room["accessible"]:
        return False

    # Check whether the room is already booked
    for booking in room["bookings"]:

        existing_check_in = booking["check_in"]
        existing_check_out = booking["check_out"]

        # Check whether the two stays overlap
        if check_in < existing_check_out and check_out > existing_check_in:
            return False

    return True

#  BOOK A ROOM
def book_room(room, guest, check_in, check_out):

    booking = {
        "reg_id": guest["reg_id"],
        "name": guest["full_name"],
        "check_in": check_in,
        "check_out": check_out
    }
    room["bookings"].append(booking)

speakers = []

for attendee in eligible_attendees:

    if attendee["ticket_type_normalized"] == "SPEAKER":
        speakers.append(attendee)


print("\n SPEAKER ALLOCATION ")
print("Total speakers:", len(speakers))

print("\n SPEAKER DETAILS ")

for speaker in speakers:

    print(
        speaker["reg_id"],
        "|",
        speaker["full_name"],
        "| Check-in:", speaker["check_in_normalized"],
        "| Check-out:", speaker["check_out_normalized"],
        "| Accessible:", is_accessibility_required(speaker)
    )

 # STEP 6: ACTUAL SPEAKER ROOM ALLOCATION
speaker_allocations = []

# Process speakers with earlier check-in dates first.
speakers.sort(
    key=lambda speaker: (
        speaker["check_in_normalized"],
        speaker["check_out_normalized"]
    )
)

# Sort CB rooms: non-accessible first, accessible last
cb_rooms = sorted(
    [room for room in room_inventory if room["hotel_id"] == "CB"],
    key=lambda room: room["accessible"]
)

for speaker in speakers:

    check_in = speaker["check_in_normalized"]
    check_out = speaker["check_out_normalized"]

    needs_accessible = is_accessibility_required(speaker)

    allocated_room = None

    # Search CB rooms in the sorted order
    for room in cb_rooms:

        if is_room_available(
            room,
            check_in,
            check_out,
            needs_accessible
        ):

            allocated_room = room
            break

    if allocated_room is not None:

        book_room(
            allocated_room,
            speaker,
            check_in,
            check_out
        )

        allocation = {
            "reg_id": speaker["reg_id"],
            "name": speaker["full_name"],
            "hotel_id": "CB",
            "room_no": allocated_room["room_no"],
            "check_in": check_in,
            "check_out": check_out
        }

        speaker_allocations.append(allocation)

    else:

        print(
            "UNALLOCATED SPEAKER:",
            speaker["reg_id"],
            speaker["full_name"],
            "- No suitable CB room available"
        )


print("\n===== SPEAKER ROOM ALLOCATION REPORT =====")

print("Total speakers:", len(speakers))
print("Successfully allocated:", len(speaker_allocations))
print("Not allocated:", len(speakers) - len(speaker_allocations))

for allocation in speaker_allocations:

    print(
        allocation["reg_id"],
        "|",
        allocation["name"],
        "| Hotel:", allocation["hotel_id"],
        "| Room:", allocation["room_no"],
        "|",
        allocation["check_in"],
        "to",
        allocation["check_out"]
    )

# Display speaker allocation report
print("\nSPEAKER ROOM ALLOCATION REPORT ")

print("Total speakers:", len(speakers))
print("Successfully allocated:", len(speaker_allocations))
print("Not allocated:", len(speakers) - len(speaker_allocations))

for allocation in speaker_allocations:

    print(
        allocation["reg_id"],
        "|",
        allocation["name"],
        "| Hotel:", allocation["hotel_id"],
        "| Room:", allocation["room_no"],
        "|",
        allocation["check_in"],
        "to",
        allocation["check_out"]
    )

print("\n CB ROOM ACCESSIBILITY CHECK")

for room in room_inventory:

    if room["hotel_id"] == "CB":

        print(
            room["room_no"],
            "| Accessible:",
            room["accessible"]
        )

        # STEP 7: IDENTIFY ACCESSIBILITY-REQUIRED GUESTS
# ============================================================

accessible_guests = []

for attendee in eligible_attendees:

    # Exclude speakers because they are already allocated
    if attendee["ticket_type_normalized"] == "SPEAKER":
        continue

    if is_accessibility_required(attendee):
        accessible_guests.append(attendee)


print("\n ACCESSIBILITY-REQUIRED GUESTS")

print("Total guests:", len(accessible_guests))

for guest in accessible_guests:

    print(
        guest["reg_id"],
        "|",
        guest["full_name"],
        "| Email:", guest["email"],
        "| Check-in:", guest["check_in_normalized"],
        "| Check-out:", guest["check_out_normalized"],
        "| Roommate request:", guest["roommate_request"]
    )


# : ACCESSIBLE ROOM ALLOCATION
accessible_allocations = []

# Process guests with earlier check-in dates first.
# For equal check-in dates, process longer stays first.
accessible_guests.sort(
    key=lambda guest: (
        guest["check_in_normalized"],
        guest["check_out_normalized"]
    ),
    reverse=False
)

# Collect accessible rooms from all contracted hotels.
# CB rooms will be considered first, followed by PG.
accessible_rooms = [
    room for room in room_inventory
    if room["accessible"] is True
]

for guest in accessible_guests:
    check_in = guest["check_in_normalized"]
    check_out = guest["check_out_normalized"]

    allocated_room = None

    # Search for an available accessible room
    for room in accessible_rooms:

        if is_room_available(
            room,
            check_in,
            check_out,
            needs_accessible=True
        ):
            allocated_room = room
            break

    # If a suitable accessible room is found
    if allocated_room is not None:

        book_room(
            allocated_room,
            guest,
            check_in,
            check_out
        )
        allocation = {
            "reg_id": guest["reg_id"],
            "name": guest["full_name"],
            "hotel_id": room["hotel_id"],
            "room_no": room["room_no"],
            "check_in": check_in,
            "check_out": check_out
        }
        accessible_allocations.append(allocation)

    else:
        print(
            "UNALLOCATED ACCESSIBLE GUEST:",
            guest["reg_id"],
            guest["full_name"],
            "- No accessible contracted room available"
        )


# Display allocation report
print("\n ACCESSIBLE ROOM ALLOCATION REPORT")
print("Total accessible guests:", len(accessible_guests))
print("Successfully allocated:", len(accessible_allocations))

print(
    "Not allocated:",
    len(accessible_guests) - len(accessible_allocations)
)

for allocation in accessible_allocations:

    print(
        allocation["reg_id"],
        "|",
        allocation["name"],
        "| Hotel:", allocation["hotel_id"],
        "| Room:", allocation["room_no"],
        "|",
        allocation["check_in"],
        "to",
        allocation["check_out"]
    )

#  INSPECT ROOMMATE REQUESTS
print("\nROOMMATE REQUEST INSPECTION")

request_count = 0

for attendee in eligible_attendees:
    if attendee["ticket_type_normalized"] == "SPEAKER":
        continue

    request = attendee["roommate_request"].strip()

    if request:
        request_count += 1

        print(
            attendee["reg_id"],
            "|",
            attendee["full_name"],
            "| Request:", request
        )

print("\nTotal non-empty roommate requests:", request_count)


#  MUTUAL ROOMMATE MATCHING

# Guests already allocated rooms should not be matched again.
already_allocated_ids = {
    allocation["reg_id"]
    for allocation in speaker_allocations + accessible_allocations
}

# Remaining eligible guests (excluding speakers and
# guests already allocated accessible rooms)
remaining_guests = [
    guest for guest in eligible_attendees
    if guest["reg_id"] not in already_allocated_ids
    and guest["ticket_type_normalized"] != "SPEAKER"
]


# Convert names into lowercase words for comparison
def normalize_name(name):
    return re.findall(r"[a-z0-9]+", name.lower().strip())

# Resolve a roommate request to exactly one eligible guest
def resolve_roommate_request(request, current_guest, candidates):

    request = request.strip()

    if not request:
        return None, "EMPTY REQUEST"

    # First, check whether the request is an email address
    if "@" in request:

        requested_email = request.lower()

        matches = [
            guest for guest in candidates
            if guest["email_normalized"] == requested_email
        ]

    else:
        requested_words = normalize_name(request)
        matches = []

        for guest in candidates:
            guest_words = normalize_name(guest["full_name"])

            # Each requested word must match the beginning
            # of the corresponding guest name word.
            if (
                len(requested_words) <= len(guest_words)
                and all(
                    guest_words[index].startswith(word)
                    for index, word in enumerate(requested_words)
                )
            ):
                matches.append(guest)

    # Remove the current guest from possible matches
    matches = [
        guest for guest in matches
        if guest["reg_id"] != current_guest["reg_id"]
    ]

    if len(matches) == 1:
        return matches[0], "RESOLVED"

    elif len(matches) > 1:
        return None, "AMBIGUOUS REQUEST"

    else:
        return None, "NO MATCH FOUND"

# Resolve all roommate requests
resolved_requests = {}
unresolved_requests = []

for guest in remaining_guests:
    request = guest["roommate_request"].strip()

    if not request:
        continue

    matched_guest, result = resolve_roommate_request(
        request,
        guest,
        remaining_guests
    )
    if matched_guest is not None:
        resolved_requests[guest["reg_id"]] = matched_guest["reg_id"]

    else:
        unresolved_requests.append({
            "reg_id": guest["reg_id"],
            "name": guest["full_name"],
            "request": request,
            "reason": result
        })

# Identify mutual roommate pairs
mutual_pairs = []
matched_ids = set()

guest_by_id = {
    guest["reg_id"]: guest
    for guest in remaining_guests
}

for guest in remaining_guests:
    guest_id = guest["reg_id"]

    if guest_id in matched_ids:
        continue
    requested_id = resolved_requests.get(guest_id)

    if requested_id is None:
        continue

    # Check whether the other guest also requests this guest
    if resolved_requests.get(requested_id) != guest_id:
        continue

    guest2 = guest_by_id[requested_id]

    # Check whether their stays overlap
    check_in_1 = guest["check_in_normalized"]
    check_out_1 = guest["check_out_normalized"]

    check_in_2 = guest2["check_in_normalized"]
    check_out_2 = guest2["check_out_normalized"]

    if not (
        max(check_in_1, check_in_2)
        < min(check_out_1, check_out_2)
    ):
        continue

    # A valid mutual pair has been identified
    mutual_pairs.append((guest, guest2))

    matched_ids.add(guest_id)
    matched_ids.add(requested_id)

# Display results
print("\n ROOMMATE MATCHING REPORT ")

print("Remaining eligible guests:", len(remaining_guests))
print("Successfully resolved requests:", len(resolved_requests))
print("Mutual roommate pairs:", len(mutual_pairs))
print("Guests in mutual pairs:", len(matched_ids))

print("\n MUTUAL ROOMMATE PAIRS ")

for guest1, guest2 in mutual_pairs:

    print(
        guest1["reg_id"],
        guest1["full_name"],
        "<-->",
        guest2["reg_id"],
        guest2["full_name"]
    )

print("\nUNRESOLVED REQUESTS ")

for item in unresolved_requests:

    print(
        item["reg_id"],
        "|",
        item["name"],
        "| Request:", item["request"],
        "| Reason:", item["reason"]
    )

print("\n REMAINING UNMATCHED GUESTS ")

unmatched_guests = [
    guest for guest in remaining_guests
    if guest["reg_id"] not in matched_ids
]
print("Guests without a mutual roommate:", len(unmatched_guests))

print("\n MUTUAL PAIR DATA")

print("Type:", type(mutual_pairs))
print("First pair:", mutual_pairs[0])

print("\nFirst guest:")
print(mutual_pairs[0][0])

print("\nSecond guest:")
print(mutual_pairs[0][1])


# ALLOCATE ROOMS TO MUTUAL ROOMMATE PAIRS
roommate_allocations = []

unallocated_roommate_pairs = []

# Process every mutual roommate pair
for pair in mutual_pairs:
    guest1 = pair[0]
    guest2 = pair[1]

    # Find the combined stay period
    check_in = min(
        guest1["check_in_normalized"],
        guest2["check_in_normalized"]
    )
    check_out = max(
        guest1["check_out_normalized"],
        guest2["check_out_normalized"]
    )
    # Check whether either guest needs an accessible room
    needs_accessible = (
        is_accessibility_required(guest1)
        or is_accessibility_required(guest2)
    )
    room_found = False

    # Try contracted hotel rooms first
    for room in room_inventory:

        if is_room_available(
            room,
            check_in,
            check_out,
            needs_accessible
        ):
            # Book the same room for both guests
            book_room(
                room,
                guest1,
                guest1["check_in_normalized"],
                guest1["check_out_normalized"]
            )
            book_room(
                room,
                guest2,
                guest2["check_in_normalized"],
                guest2["check_out_normalized"]
            )
            # Store allocation information
            roommate_allocations.append({
                "guest1": guest1,
                "guest2": guest2,
                "hotel_id": room["hotel_id"],
                "room_no": room["room_no"]
            })
            room_found = True
            break

    # If no contracted room is available
    if not room_found:

        unallocated_roommate_pairs.append(pair)

# Display allocation report
print("\n ROOMMATE PAIR ALLOCATION REPORT")

print("Total mutual pairs:", len(mutual_pairs))
print("Successfully allocated pairs:", len(roommate_allocations))
print("Unallocated pairs:", len(unallocated_roommate_pairs))

print("\n ROOMMATE ROOM ALLOCATIONS")

for allocation in roommate_allocations:

    guest1 = allocation["guest1"]
    guest2 = allocation["guest2"]

    print(
        guest1["reg_id"],
        guest1["full_name"],
        "<-->",
        guest2["reg_id"],
        guest2["full_name"],
        "| Hotel:", allocation["hotel_id"],
        "| Room:", allocation["room_no"]
    )


# ALLOCATE INDIVIDUAL ROOMS TO UNMATCHED GUESTS
individual_allocations = []

unallocated_individual_guests = []

# Sort guests by check-in date
unmatched_guests.sort(
    key=lambda guest: guest["check_in_normalized"]
)

# Process each unmatched guest
for guest in unmatched_guests:

    check_in = guest["check_in_normalized"]
    check_out = guest["check_out_normalized"]

    needs_accessible = is_accessibility_required(guest)

    room_found = False

    # Search all contracted hotel rooms
    for room in room_inventory:

        if is_room_available(
            room,
            check_in,
            check_out,
            needs_accessible
        ):
            # Allocate the room to this guest
            book_room(
                room,
                guest,
                check_in,
                check_out
            )
            # Store allocation details
            individual_allocations.append({
                "guest": guest,
                "hotel_id": room["hotel_id"],
                "room_no": room["room_no"]
            })
            room_found = True
            break

    # No contracted room available
    if not room_found:
        unallocated_individual_guests.append(guest)


# Display allocation report
print("\nINDIVIDUAL ROOM ALLOCATION REPORT")

print("Total unmatched guests:", len(unmatched_guests))

print(
    "Successfully allocated individual rooms:",
    len(individual_allocations)
)
print(
    "Guests requiring overflow:",
    len(unallocated_individual_guests)
)

print("\nINDIVIDUAL ROOM ALLOCATIONS")

for allocation in individual_allocations:
    guest = allocation["guest"]

    print(
        guest["reg_id"],
        guest["full_name"],
        "| Hotel:", allocation["hotel_id"],
        "| Room:", allocation["room_no"]
    )


# OVERFLOW ROOM ALLOCATION
overflow_allocations = []

# Get overflow hotel information from hotels.json
overflow_hotel = hotels["overflow"]

overflow_hotel_id = overflow_hotel["hotel_id"]
overflow_hotel_name = overflow_hotel["name"]
overflow_rate = overflow_hotel["rate_inr_per_room_night"]

print("\n OVERFLOW ROOM ALLOCATION")

print("Overflow hotel:", overflow_hotel_name)
print("Guests requiring overflow:", len(unallocated_individual_guests))

# Allocate one private overflow room to each unallocated guest
for guest in unallocated_individual_guests:

    check_in = guest["check_in_normalized"]
    check_out = guest["check_out_normalized"]

    # Calculate number of nights
    check_in_date = datetime.strptime(check_in, "%Y-%m-%d")
    check_out_date = datetime.strptime(check_out, "%Y-%m-%d")

    room_nights = (check_out_date - check_in_date).days

    # Generate a unique overflow room number
    room_no = f"OVERFLOW-{len(overflow_allocations) + 1:03d}"

    # Calculate cost for this guest
    allocation_cost = room_nights * overflow_rate

    # Store overflow allocation details
    allocation = {
        "reg_id": guest["reg_id"],
        "name": guest["full_name"],
        "hotel_id": overflow_hotel_id,
        "room_no": room_no,
        "check_in": check_in,
        "check_out": check_out,
        "room_nights": room_nights,
        "cost": allocation_cost
    }
    overflow_allocations.append(allocation)

# Display overflow allocation report
print("\n OVERFLOW ALLOCATION REPORT")

print("Total overflow guests:", len(overflow_allocations))

for allocation in overflow_allocations:
    print(
        allocation["reg_id"],
        "|",
        allocation["name"],
        "| Room:", allocation["room_no"],
        "|",
        allocation["check_in"],
        "to",
        allocation["check_out"],
        "| Nights:", allocation["room_nights"],
        "| Cost: ₹", allocation["cost"]
    )

#  ALLOCATION AUDIT
print("\n OVERALL ALLOCATION SUMMARY")

print("Eligible attendees:", len(eligible_attendees))
print("Speaker allocations:", len(speaker_allocations))
print("Accessible allocations:", len(accessible_allocations))
print("Mutual roommate pairs:", len(roommate_allocations))
print("Guests in mutual pairs:", len(roommate_allocations) * 2)
print("Individual allocations:", len(individual_allocations))

print(
    "Unallocated roommate pairs:",
    len(unallocated_roommate_pairs)
)
print(
    "Unallocated individual guests:",
    len(unallocated_individual_guests)
)

# Identify suspicious attendee names
print("\nSUSPICIOUS ATTENDEE NAMES")

for guest in eligible_attendees:
    name = guest["full_name"].strip().lower()

    if (
        name in ["asdf", "test test", "test user", "demo attendee"]
        or "ignore" in name
    ):
        print(
            guest["reg_id"],
            "|",
            guest["full_name"]
        )

# FINAL ALLOCATION ACCOUNTING
allocated_ids = set()

# 1. Speaker allocations
for allocation in speaker_allocations:
    allocated_ids.add(allocation["reg_id"])

# 2. Accessible allocations
for allocation in accessible_allocations:
    allocated_ids.add(allocation["reg_id"])

# 3. Mutual roommate allocations
for allocation in roommate_allocations:
    allocated_ids.add(allocation["guest1"]["reg_id"])
    allocated_ids.add(allocation["guest2"]["reg_id"])

# 4. Individual allocations
for allocation in individual_allocations:
    allocated_ids.add(allocation["guest"]["reg_id"])

# 5. Overflow allocations
for allocation in overflow_allocations:
    allocated_ids.add(allocation["reg_id"])

# FINAL COUNT
print("\n FINAL ACCOUNTING")

print("Unique allocated guests:", len(allocated_ids))

print(
    "Eligible guests not yet allocated:",
    len([
        guest for guest in eligible_attendees
        if guest["reg_id"] not in allocated_ids
    ])
)


#  OVERFLOW COST CALCULATION
print("\n OVERFLOW COST SUMMARY")

# Store the number of occupied overflow rooms for each night
overflow_rooms_per_night = defaultdict(int)

total_overflow_room_nights = 0
total_overflow_cost = 0

for allocation in overflow_allocations:
    check_in = datetime.strptime(
        allocation["check_in"], "%Y-%m-%d"
    )
    check_out = datetime.strptime(
        allocation["check_out"], "%Y-%m-%d"
    )
    # Count every occupied night.
    # Checkout date is excluded.
    current_date = check_in

    while current_date < check_out:
        date_key = current_date.strftime("%Y-%m-%d")
        overflow_rooms_per_night[date_key] += 1
        total_overflow_room_nights += 1
        current_date += timedelta(days=1)

# Calculate total cost
total_overflow_cost = (
    total_overflow_room_nights * overflow_rate
)

# Display night-wise occupancy and cost
print("\nNIGHT-WISE OVERFLOW SUMMARY")

for date, room_count in sorted(overflow_rooms_per_night.items()):

    nightly_cost = room_count * overflow_rate

    print(
        date,
        "| Rooms:", room_count,
        "| Cost: ₹", nightly_cost
    )

print("\nTOTAL OVERFLOW ROOM-NIGHTS:",
      total_overflow_room_nights)

print("RATE PER ROOM-NIGHT: ₹", overflow_rate)
print("TOTAL OVERFLOW COST: ₹", total_overflow_cost)


# FINAL VALIDATION TEST :
all_assignments = []

# 1. Speaker allocations
for allocation in speaker_allocations:
    all_assignments.append({
        "reg_id": allocation["reg_id"],
        "hotel_id": allocation["hotel_id"],
        "room_no": allocation["room_no"],
        "check_in": allocation["check_in"],
        "check_out": allocation["check_out"]
    })

# 2. Accessible allocations
for allocation in accessible_allocations:
    all_assignments.append({
        "reg_id": allocation["reg_id"],
        "hotel_id": allocation["hotel_id"],
        "room_no": allocation["room_no"],
        "check_in": allocation["check_in"],
        "check_out": allocation["check_out"]
    })

# 3. Mutual roommate allocations
for allocation in roommate_allocations:

    guest1 = allocation["guest1"]
    guest2 = allocation["guest2"]

    all_assignments.append({
        "reg_id": guest1["reg_id"],
        "hotel_id": allocation["hotel_id"],
        "room_no": allocation["room_no"],
        "check_in": guest1["check_in_normalized"],
        "check_out": guest1["check_out_normalized"]
    })

    all_assignments.append({
        "reg_id": guest2["reg_id"],
        "hotel_id": allocation["hotel_id"],
        "room_no": allocation["room_no"],
        "check_in": guest2["check_in_normalized"],
        "check_out": guest2["check_out_normalized"]
    })

# 4. Individual allocations
for allocation in individual_allocations:

    guest = allocation["guest"]

    all_assignments.append({
        "reg_id": guest["reg_id"],
        "hotel_id": allocation["hotel_id"],
        "room_no": allocation["room_no"],
        "check_in": guest["check_in_normalized"],
        "check_out": guest["check_out_normalized"]
    })

# 5. Overflow allocations
for allocation in overflow_allocations:
    all_assignments.append({
        "reg_id": allocation["reg_id"],
        "hotel_id": allocation["hotel_id"],
        "room_no": allocation["room_no"],
        "check_in": allocation["check_in"],
        "check_out": allocation["check_out"]
    })

print("\nTotal assignment records:", len(all_assignments))


# FINAL VALIDATION - ALL 9 CHECKS

# Lookup dictionaries
registration_by_id = {
    a["reg_id"]: a for a in registrations
}
eligible_by_id = {
    a["reg_id"]: a for a in eligible_attendees
}

# Allowed mutual roommate pairs
allowed_pairs = set()

for allocation in roommate_allocations:
    allowed_pairs.add(frozenset([
        allocation["guest1"]["reg_id"],
        allocation["guest2"]["reg_id"]
    ]))

# Accessible room lookup
room_accessibility = {
    (r["hotel_id"], r["room_no"]): r["accessible"]
    for r in room_inventory
}
overflow_id = hotels["overflow"]["hotel_id"]

# Group assignments by guest
guest_assignments = defaultdict(list)

for a in all_assignments:
    guest_assignments[a["reg_id"]].append(a)

# Group room occupancy by room and night
room_occupancy = defaultdict(list)

for a in all_assignments:
    start = datetime.strptime(a["check_in"], "%Y-%m-%d")
    end = datetime.strptime(a["check_out"], "%Y-%m-%d")

    current = start

    while current < end:
        date = current.strftime("%Y-%m-%d")
        key = (a["hotel_id"], a["room_no"], date)
        room_occupancy[key].append(a["reg_id"])
        current += timedelta(days=1)

# VALIDATION 1 : Every housed guest has a valid registration
v1 = all(
    a["reg_id"] in registration_by_id
    for a in all_assignments
)

# VALIDATION 2 : No cancelled registration is housed
v2 = all(
    normalize_status(registration_by_id[a["reg_id"]]["status"])
    != "CANCELLED"
    for a in all_assignments
    if a["reg_id"] in registration_by_id
)

# VALIDATION 2B: No superseded registration is housed

superseded_ids_for_validation = {
    attendee["reg_id"]
    for attendee in superseded_registrations
}

v2b = all(
    assignment["reg_id"] not in superseded_ids_for_validation
    for assignment in all_assignments
)

# VALIDATION 3 : One fixed room for the entire stay
v3 = True

for reg_id, assignments in guest_assignments.items():

    if len(assignments) != 1:
        v3 = False
        break

    if reg_id in eligible_by_id:
        a = assignments[0]
        guest = eligible_by_id[reg_id]

        if (
            a["check_in"] != guest["check_in_normalized"]
            or a["check_out"] != guest["check_out_normalized"]
        ):
            v3 = False
            break


# VALIDATION 4 : Every required guest is accounted for
required_ids = set(eligible_by_id)
assigned_ids = set(guest_assignments)

v4 = required_ids == assigned_ids

# VALIDATION 5 : No unrelated guests share rooms
v5 = True

for i in range(len(all_assignments)):
    for j in range(i + 1, len(all_assignments)):

        a = all_assignments[i]
        b = all_assignments[j]

        if a["reg_id"] == b["reg_id"]:
            continue

        same_room = (
            a["hotel_id"] == b["hotel_id"]
            and a["room_no"] == b["room_no"]
        )

        overlap = (
            a["check_in"] < b["check_out"]
            and a["check_out"] > b["check_in"]
        )

        if same_room and overlap:
            pair = frozenset([a["reg_id"], b["reg_id"]])

            if pair not in allowed_pairs:
                v5 = False


#  VALIDATION 6 : Maximum two occupants per room at any time
v6 = all(
    len(occupants) <= 2
    for occupants in room_occupancy.values()
)


# VALIDATION 7 : Speakers at CB with private rooms
v7 = True

for a in all_assignments:

    guest = registration_by_id.get(a["reg_id"])

    if guest is None:
        continue

    if normalize_ticket(guest["ticket_type"]) == "SPEAKER":

        if a["hotel_id"] != "CB":
            v7 = False

        for b in all_assignments:

            if a["reg_id"] == b["reg_id"]:
                continue

            same_room = (
                a["hotel_id"] == b["hotel_id"]
                and a["room_no"] == b["room_no"]
            )

            overlap = (
                a["check_in"] < b["check_out"]
                and a["check_out"] > b["check_in"]
            )

            if same_room and overlap:
                v7 = False


# VALIDATION 8 : Accessibility requirements satisfied
v8 = True

for a in all_assignments:

    guest = eligible_by_id.get(a["reg_id"])

    if guest and is_accessibility_required(guest):

        room_key = (a["hotel_id"], a["room_no"])

        if room_accessibility.get(room_key, False) is not True:
            v8 = False


# VALIDATION 9 : Overflow cost independently recalculated
calculated_nights = 0

for a in all_assignments:

    if a["hotel_id"] == overflow_id:

        start = datetime.strptime(a["check_in"], "%Y-%m-%d")
        end = datetime.strptime(a["check_out"], "%Y-%m-%d")

        calculated_nights += (end - start).days

calculated_cost = calculated_nights * overflow_rate

v9 = (
    calculated_nights == total_overflow_room_nights
    and calculated_cost == total_overflow_cost
)


#FINAL REPORT 
checks = [
    ("Every housed guest has valid registration", v1),
    ("No cancelled registration is housed", v2),
    ("No superseded registration is housed", v2b),
    ("Every guest has one fixed room for entire stay", v3),
    ("Every required guest is accounted for", v4),
    ("No unrelated guests share rooms", v5),
    ("No room has more than 2 occupants", v6),
    ("Speakers are at CB with private rooms", v7),
    ("Accessibility requirements are satisfied", v8),
    ("Overflow cost is calculated correctly", v9)
]

print("\n FINAL VALIDATION REPORT")

for number, (description, passed) in enumerate(checks, 1):
    print(
        f"{number}. {description}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

passed_count = sum(passed for _, passed in checks)
failed_count = len(checks) - passed_count

print("Total checks:", len(checks))
print("Passed:", passed_count)
print("Failed:", failed_count)

if failed_count == 0:
    print("\nALL 10VALIDATIONS PASSED")
else:
    print("\nVALIDATION FAILED - REVIEW ALLOCATION")


#  GENERATE FINAL OUTPUT FILES

# Create output folder
os.makedirs("out", exist_ok=True)

# Registration lookup
registration_by_id = {
    attendee["reg_id"]: attendee
    for attendee in registrations
}


# 1. GENERATE ROOMING_LIST.CSV
rooming_rows = []

for assignment in all_assignments:

    guest = registration_by_id[assignment["reg_id"]]

    rooming_rows.append({
        "reg_id": assignment["reg_id"],
        "name": guest["full_name"],
        "hotel_id": assignment["hotel_id"],
        "room_no": assignment["room_no"],
        "check_in": assignment["check_in"],
        "check_out": assignment["check_out"]
    })
# Sort for consistent output
rooming_rows.sort(
    key=lambda row: (
        row["hotel_id"],
        row["room_no"],
        row["check_in"],
        row["reg_id"]
    )
)

with open("out/rooming_list.csv", "w", newline="", encoding="utf-8") as file:

    fieldnames = [
        "reg_id",
        "name",
        "hotel_id",
        "room_no",
        "check_in",
        "check_out"
    ]

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rooming_rows)

print("Rooming list created:", len(rooming_rows), "assignments")


# 2. GENERATE EXCEPTIONS.CSV
assigned_ids = {
    assignment["reg_id"]
    for assignment in all_assignments
}

exceptions = []

# Registration IDs whose older submissions were superseded
superseded_ids = {
    attendee["reg_id"]
    for attendee in superseded_registrations
}

# Registration IDs in duplicate groups requiring manual review
manual_review_ids = {
    attendee["reg_id"]
    for records in manual_review_duplicate_groups.values()
    for attendee in records
}

contract_start = "2027-02-03"
contract_end = "2027-02-07"

for attendee in registrations:

    reg_id = attendee["reg_id"]

     # Older duplicate submission
    if reg_id in superseded_ids:
        exceptions.append({
            "reg_id": reg_id,
            "action": "SUPERSEDED",
            "reason": "Older submission replaced by a later submission with the same email"
        })
        continue

    # Duplicate group cannot be resolved automatically
    if reg_id in manual_review_ids:
        exceptions.append({
            "reg_id": reg_id,
            "action": "MANUAL_REVIEW",
            "reason": "Duplicate email group has tied or invalid submission timestamps"
        })
        continue

    # Explicitly record excluded test registrations
    if reg_id in test_registration_ids:
        exceptions.append({
            "reg_id": reg_id,
            "action": "EXCLUDED_TEST",
            "reason": "Test registration excluded from room allocation"
        })
        continue

    # Skip guests who have been allocated
    if reg_id in assigned_ids:
        continue

    reasons = []

    # Check registration status
    status = normalize_status(attendee["status"])

    if status == "CANCELLED":
        reasons.append("Registration cancelled")

    elif status != "CONFIRMED":
        reasons.append("Registration not confirmed or status unrecognized")

    # Check accommodation requirement
    accommodation = normalize_accommodation(
        attendee["accommodation_needed"]
    )

    if accommodation == "NO":
        reasons.append("Accommodation not required")

    elif accommodation != "YES":
        reasons.append("Accommodation requirement unclear or unrecognized")

    # Check ticket type
    ticket = normalize_ticket(attendee["ticket_type"])

    if ticket is None:
        reasons.append("Unrecognized ticket type")

    # Check dates
    check_in = parse_date(attendee["check_in"])
    check_out = parse_date(attendee["check_out"])

    if check_in is None or check_out is None:
        reasons.append("Invalid or missing check-in/check-out date")

    else:
        if check_out <= check_in:
            reasons.append("Invalid stay duration")

        if check_in < contract_start or check_out > contract_end:
            reasons.append("Stay outside hotel contract window")

    # Fallback reason if no specific reason was identified
    if not reasons:
        reasons.append("Not allocated - requires manual review")

    exceptions.append({
        "reg_id": reg_id,
        "action": "NOT_HOUSED",
        "reason": "; ".join(reasons)
    })

with open("out/exceptions.csv", "w", newline="", encoding="utf-8") as file:

    fieldnames = ["reg_id", "action", "reason"]

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(exceptions)

print("Exceptions file created:", len(exceptions), "records")


# 3. GENERATE SUMMARY.TXT
# Count occupied rooms per hotel per night
rooms_per_night = defaultdict(set)

for assignment in all_assignments:

    start = datetime.strptime(
        assignment["check_in"], "%Y-%m-%d"
    )
    end = datetime.strptime(
        assignment["check_out"], "%Y-%m-%d"
    )
    current_date = start

    while current_date < end:

        date_key = current_date.strftime("%Y-%m-%d")
        rooms_per_night[
            (assignment["hotel_id"], date_key)
        ].add(assignment["room_no"])
        current_date += timedelta(days=1)

# Calculate overflow figures independently
calculated_overflow_nights = 0

for assignment in all_assignments:

    if assignment["hotel_id"] == overflow_id:

        start = datetime.strptime(
            assignment["check_in"], "%Y-%m-%d"
        )
        end = datetime.strptime(
            assignment["check_out"], "%Y-%m-%d"
        )
        calculated_overflow_nights += (end - start).days

calculated_overflow_cost = (
    calculated_overflow_nights * overflow_rate
)


# Write summary file
with open("out/summary.txt", "w", encoding="utf-8") as file:

    file.write("KONKAN TECH SUMMIT 2027 - ROOM ALLOCATION SUMMARY\n")
    file.write("=" * 55 + "\n\n")

    file.write("TOTAL ALLOCATED GUESTS: ")
    file.write(str(len(all_assignments)) + "\n")

    file.write("TOTAL EXCEPTIONS: ")
    file.write(str(len(exceptions)) + "\n\n")

    file.write("ROOMS USED PER HOTEL PER NIGHT\n")
    file.write("-" * 40 + "\n")

    for (hotel_id, date), rooms in sorted(rooms_per_night.items()):

        file.write(
            f"{date} | {hotel_id} | "
            f"{len(rooms)} rooms used\n"
        )

    file.write("\nOVERFLOW COST SUMMARY\n")
    file.write("-" * 40 + "\n")

    file.write(f"Overflow hotel: {overflow_hotel_name}\n")
    file.write(f"Rate per room-night: Rs. {overflow_rate:,}\n")
    file.write(
        f"Total overflow room-nights: "
        f"{calculated_overflow_nights}\n"
    )
    file.write(
        f"Total overflow cost: "
        f"Rs. {calculated_overflow_cost:,}\n"
    )


# FINAL OUTPUT REPORT
print("\n========== OUTPUT FILES CREATED ==========")

print("1. out/rooming_list.csv")
print("   Guest assignments:", len(rooming_rows))

print("\n2. out/exceptions.csv")
print("   Exception records:", len(exceptions))

print("\n3. out/summary.txt")
print("   Overflow room-nights:", calculated_overflow_nights)
print("   Overflow cost: Rs.", calculated_overflow_cost)

print("\nALL THREE OUTPUT FILES GENERATED SUCCESSFULLY")



