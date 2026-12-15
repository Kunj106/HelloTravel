RoomBlock – Konkan Tech Summit 2027

1) Problem Statement :

Konkan Tech Summit 2027 requires accommodation arrangements for registered attendees across multiple hotels during the event.
The registration data contains information such as attendee details, ticket types, accommodation requirements, check-in and check-out dates, roommate preferences, and accessibility needs. Hotel information is provided separately and includes room inventory, accessible room availability, venue distance, contract dates, and overflow accommodation rates.
The objective of this project is to develop a Python-based room allocation system that processes the registration data, determines which attendees are eligible for accommodation, matches compatible roommates, and assigns rooms while satisfying all mandatory constraints.


2) Key allocation requirements :

The system must ensure that:

a) Only eligible, confirmed attendees who require accommodation are allocated rooms.
b) Every attendee is assigned one fixed room for their entire stay.
c) A room can accommodate a maximum of two guests at a time.
d) Two attendees can share a room only when they have made mutual roommate requests and their stays overlap.
e) Speakers must receive private rooms at Caravela Bay Resort (the event venue hotel).
f) Attendees with accessibility requirements must be assigned accessible rooms.
g) Contracted hotel inventory should be used before assigning attendees to overflow accommodation.
h) Overflow accommodation costs must be calculated using the applicable room-night rate.
i) Every eligible attendee must either receive an allocation or be recorded as an exception.
j) Final allocations must be validated against the mandatory rules.
k) The allocation process prioritizes satisfying hard constraints before considering preferences such as hotel proximity and room sharing.


2. Seven Stages of the Solution

The project is divided into seven major stages, making the allocation process easier to understand, maintain, and troubleshoot.

Stage 1 – Read Input Files

The program begins by reading the two input files:
registrations.csv – contains attendee registration details.
hotels.json – contains hotel inventory, accessibility information, contract details, and overflow accommodation information.

Python's built-in csv module is used to read the CSV file, while the json module is used to load the hotel configuration.
Registration rows are read as dictionaries so that individual attendee information can be accessed using column names.

Stage 2 – Clean and Normalize Registration Data

Raw registration data may contain inconsistent formatting, missing values, duplicate submissions, and invalid entries.
This stage prepares the data for allocation by:
Normalizing email addresses and text fields.
Standardizing ticket types, accommodation responses, and registration statuses.
Parsing check-in, check-out, and submission timestamps.
Identifying missing or invalid information.
Detecting duplicate email addresses.
Retaining the latest submission when multiple valid submissions exist for the same email.
Marking older submissions as superseded.
Identifying test registrations and excluding them from allocation.
Duplicate records with tied or invalid submission timestamps are flagged for manual review rather than being resolved arbitrarily.


Stage 3 – Determine Eligible Attendees

After cleaning the data, the program determines which attendees qualify for accommodation.

An attendee must satisfy the applicable eligibility conditions:
Registration status must be confirmed.
Accommodation must be requested.
Ticket type must be recognized.
Check-in and check-out dates must be valid.
The stay must fall within the applicable contract window.
The registration must not be excluded as a test or superseded submission.
The contract window is:

Parameter
Date
First permitted check-in
3 February 2027
Last permitted check-out
7 February 2027
Accommodation nights
3, 4, 5 and 6 February 2027

Check-out dates are treated as exclusive. For example, a guest checking in on 4 February and checking out on 7 February occupies a room for three nights.
Only eligible attendees proceed to the allocation stages. Other registrations are retained for exception reporting.


Stage 4 – Match Roommates

The roommate matching stage identifies attendees who can legitimately share a room.
The system follows a mutual-request approach:
Attendee A must request Attendee B.
Attendee B must also request Attendee A.
Both attendees must be eligible for accommodation.
Their stays must overlap.
Neither attendee can be a speaker who requires a private room.
One-sided roommate requests are not accepted.
The program resolves roommate requests using available attendee information, including email addresses and name matching. Ambiguous or unresolved requests are not treated as valid mutual pairs.
Successfully matched attendees are grouped together for room allocation.


Stage 5 – Allocate Hotel Rooms

Room allocation is performed in a constraint-first order to prioritize attendees with specific requirements.

The allocation sequence is:

1. Speakers
Allocated first.
Must stay at Caravela Bay Resort (CB), the venue hotel.
Receive private rooms.
Do not share rooms with other attendees.

2. Attendees requiring accessible rooms
Allocated to accessible rooms in the contracted hotels.
Accessibility requirements are checked during room availability evaluation.

3. Mutual roommate pairs
Valid mutual pairs are allocated together.
Both attendees must have compatible overlapping stays.
Their room must have sufficient capacity for both guests.

4. Individual attendees
Remaining eligible attendees are allocated individual rooms.
Each attendee retains the same room throughout their stay.

5. Overflow accommodation

If contracted hotel rooms cannot accommodate an eligible attendee, the system assigns an overflow room.
Overflow room identifiers are generated separately, such as OVERFLOW-001.
Overflow assignments are also fixed for the attendee's entire stay.
The system checks room availability using date-overlap logic. A room can be reused for another booking when the previous guest has checked out before the next guest checks in.
This allows efficient room reuse without creating overlapping bookings.


Stage 6 – Calculate Overflow Cost

After allocation, the system calculates the total overflow accommodation cost.
The overflow hotel specified in the input configuration is:
City Stay Margao
Parameter
Value
Rate per room-night
₹9,500
Capacity
Unlimited
Distance from venue
25 minutes

The calculation is:

Total Overflow Cost = Overflow Room-Nights × Rate per Room-Night
A room occupied for three nights contributes three room-nights to the calculation.
Only overflow accommodation is charged in this calculation because all contracted hotel rooms are prepaid for every night of the contract window.


Stage 7 – Validate Final Allocations

The final stage checks the generated allocations against the project's mandatory requirements.

The system performs ten validation checks:
Every housed guest has a valid registration.
No cancelled registration is housed.
No superseded registration is housed.
Every guest has one fixed room for their entire stay.
Every required eligible guest is accounted for.
No unrelated guests share a room.
No room has more than two occupants at any time.
Speakers are allocated private rooms at Caravela Bay Resort.
Accessibility requirements are satisfied.
Overflow cost is calculated correctly.
The program reports the result of each check as PASS or FAIL.
The allocation is considered validated when all ten checks pass.

3. Input Files

The project requires two input files in the project directory.

A. registrations.csv

This file contains attendee registration submissions.

Each row represents a registration submission. The file contains 341 submissions in the supplied dataset.

Important fields include:

Field

Description

reg_id

Unique registration identifier

submitted_at

Date and time of registration submission

full_name

Attendee's full name

email

Attendee's email address

ticket_type

Type of event ticket, such as delegate or speaker

status

Registration status, such as confirmed or cancelled

accommodation

Whether the attendee requires accommodation

check_in

Requested check-in date

check_out

Requested check-out date

roommate_request

Name or email of the requested roommate

accessibility_needs

Accessibility-related requirements

The program uses these fields to clean the data, determine eligibility, identify roommate pairs, and allocate rooms.

B. hotels.json

This file contains the hotel configuration and accommodation inventory.

It provides information about:

Hotel IDs and names.

Number of contracted rooms.

Number of accessible rooms.

Distance from the event venue.

Contract accommodation dates.

Overflow hotel details.

Overflow room-night rates.

Room capacity and allocation-related notes.

The supplied hotel inventory is:

Hotel

Hotel ID

Total Rooms

Accessible Rooms

Caravela Bay Resort

CB

80

6

Palm Grove Inn

PG

70

4

Sunset Sands Hotel

SS

54

0

Total



204

10

The overflow hotel is City Stay Margao, with unlimited room capacity as specified in the configuration and a rate of ₹9,500 per room-night.

The program reads this configuration rather than requiring hotel inventory and rates to be manually entered into the allocation logic.


4. Output Deliverables

After successful execution, the program generates an out folder containing three deliverables.

A. rooming_list.csv
This is the final room allocation file.
It contains the attendees who have been assigned accommodation and their corresponding room details.

The output includes information such as:

Registration ID.
Attendee name.
Email address.
Ticket type.
Check-in date.
Check-out date.
Assigned hotel.
Assigned room number.
Roommate information, where applicable.
This file can be used by the event accommodation team to coordinate guest check-ins and hotel room assignments.


B. exceptions.csv

This file records registrations that were not allocated accommodation or require separate attention.
It helps the organizing team understand why a registration was not included in the final rooming list.
Possible exception categories include:

Category
Meaning
SUPERSEDED :
An older registration replaced by a later submission
EXCLUDED_TEST :
A test registration excluded from allocation
NOT_HOUSED :
A registration that did not receive a room allocation
The file also includes relevant reasons, such as cancellation, accommodation not being required, invalid stay dates, or other eligibility issues.
This ensures that registrations are not silently discarded.


C. summary.txt

This file provides an overall report of the allocation process.

It includes:
Total number of allocated guests.
Total number of exceptions.
Rooms used per hotel per night.
Overflow room usage.
Total overflow room-nights.
Overflow accommodation cost.

It provides the organizing team with a quick overview of room utilization and additional accommodation expenses.

4) Technologies and Python Modules used

Technology / Module :
Purpose
Python 3.14.6

Main programming language
csv :
Reading registration data and writing CSV outputs
json :
Reading hotel configuration
datetime :
Parsing dates and checking stay overlaps
re :
Email validation and text matching
collections.defaultdict :
Grouping registrations and organizing data
collections.Counter :
Counting and summarizing records
os :
Creating output directories and managing file paths
uv :
Managing the Python execution environment

The project uses Python's built-in standard library and does not require third-party Python packages.

7. How to Run the Project

The following instructions are intended for teammates and beginners who may not have worked with this project before.

Step 1 – Install Python

Install Python 3.14.6 or a compatible Python version.

Download: https://www.python.org/downloads/

Verify the installation:

python --version

Step 2 – Install uv

The project uses uv to run the Python script with the required Python version.

Installation instructions: https://docs.astral.sh/uv/getting-started/installation/

Verify:

uv --version

Step 3 – Get the Project Files

You can either download the project from GitHub or clone it using Git.

To clone the repository:

git clone https://github.com/YOUR-USERNAME/RoomBlockAssignment.git

Navigate into the project directory:

cd RoomBlockAssignment

Make sure the required files are present:

demo.py
registrations.csv
hotels.json

The input files must be available locally before running the program. If the repository does not contain the original registration dataset, use an authorized copy of the input files.

Step 4 – Run the Program

Execute:

uv run --python 3.14.6 demo.py

No manual installation of additional Python packages is required.

Step 5 – Check the Results

After execution, the program generates an out folder containing:

out/
├── rooming_list.csv
├── exceptions.csv
└── summary.txt

Open the CSV files using Excel or another spreadsheet application.

Step 6 – Verify the Validation Report

A successful execution should display:

Total checks: 10
Passed: 10
Failed: 0

ALL 10 VALIDATIONS PASSED

8. GitHub – Accessing the Project

The RoomBlock project is maintained in a GitHub repository.

Repository: https://github.com/YOUR-USERNAME/RoomBlockAssignment

Clone the repository

To obtain a local copy:

git clone https://github.com/YOUR-USERNAME/RoomBlockAssignment.git
cd RoomBlockAssignment

Get the latest changes

If the repository has been updated, retrieve the latest version:

git pull origin main

Upload your changes

After making changes to the project, use:

git add .
git commit -m "Describe your changes"
git push origin main


Step 8 – Verify the Validation Report

At the end of execution, check the final validation report.

A successful run should show:

Total checks: 10
Passed: 10
Failed: 0

ALL 10 VALIDATIONS PASSED

If a validation fails, review the corresponding check and the allocation logic before using the generated rooming list.
RoomBlock automates a complex accommodation allocation process by combining data cleaning, eligibility checks, roommate matching, constraint-based room allocation, overflow cost calculation, and final validation.
The project aims to reduce manual allocation effort, improve room utilization, maintain transparent exception reporting, and ensure that the final rooming list follows the event's accommodation requirements.
The solution is structured into seven stages so that each part of the process can be understood, tested, and maintained independently.

Main execution command:
uv run --python 3.14.6 demo.py