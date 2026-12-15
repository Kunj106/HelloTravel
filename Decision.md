Algorithm Steps

Step 1 – Load Input Data :
Read registrations.csv using Python's csv.DictReader, storing each registration as a dictionary for easy access through column names.
Load hotels.json using json.load() to obtain hotel inventory, accessible room counts, contract dates, and overflow accommodation details.

Step 2 – Normalize Registration Data :
Standardize fields such as email addresses, ticket types, accommodation responses, and registration statuses to avoid inconsistencies caused by different formats or capitalization.
Convert date and timestamp strings into Python datetime objects so that date comparisons and stay calculations can be performed reliably.

Step 3 – Identify Duplicate Registrations :
Group registrations using normalized, valid email addresses and compare their submission timestamps.
Retain the latest submission and mark older submissions as SUPERSEDED. If timestamps are missing, invalid, or tied within a duplicate group, flag the group for manual review instead of making an arbitrary decision.

Step 4 – Exclude Test Registrations :
Identify known test registrations using their registration IDs and exclude them from the allocation process.
Apply this exclusion after duplicate resolution so that a latest test submission cannot cause an older superseded registration to be incorrectly restored.

Step 5 – Determine Eligible Attendees :
Process only the retained registrations and check whether each attendee has a confirmed status, requires accommodation, and has a recognized ticket type.
Validate check-in and check-out dates, ensure the stay duration is positive, and verify that the stay falls within the contract window. Only valid registrations are added to eligible_attendees.

Step 6 – Identify Accessibility Requirements :
Inspect the accessibility information provided by each eligible attendee and identify those who require accessible accommodation.
These attendees are prioritized for accessible rooms during allocation so that their requirements are not overlooked by the general room assignment process.

Step 7 – Build Room Inventory :
Generate an inventory of individual rooms using the hotel configuration, assigning each room a unique room number and storing its hotel ID, accessibility status, and booking information.
Each room maintains a list of existing bookings, allowing the algorithm to check whether the room can accommodate a new guest for the requested dates.

Step 8 – Check Room Availability :
Before assigning a room, verify that it satisfies the guest's accessibility requirement and has no conflicting booking during the requested stay.
Two bookings overlap when the new check-in date is earlier than an existing check-out date and the new check-out date is later than an existing check-in date. This treats check-out as exclusive and permits valid room reuse.

Step 9 – Allocate Speakers :
Process speakers before other attendees because they have a mandatory requirement to stay at Caravela Bay Resort (CB), the event venue hotel.
Assign each speaker a private room at CB and record the booking for their complete stay. Speakers are not included in roommate matching.

Step 10 – Allocate Accessible Attendees :
Process eligible non-speaker attendees who require accessible accommodation and search for available accessible rooms across the contracted hotels.
Assign each attendee a suitable accessible room for their entire stay, ensuring that accessibility requirements are satisfied before general room allocation.

Step 11 – Resolve Roommate Requests :
Inspect roommate requests and identify potential matches using attendee email addresses or name matching.
A roommate pair is accepted only when both attendees have requested each other, both are eligible, their stays overlap, and neither is a speaker requiring a private room. One-sided or ambiguous requests are not treated as mutual pairs.

Step 12 – Allocate Mutual Roommate Pairs :
For each valid pair, check whether a contracted room can accommodate both attendees throughout their overlapping stay.
Assign both attendees to the same room and record their individual booking dates. The room must have sufficient capacity and must not conflict with any existing booking.

Step 13 – Allocate Individual Attendees :
Process eligible attendees who have not already received rooms through speaker, accessibility, or roommate allocation.
Search the contracted room inventory for a suitable available room and assign one room for the attendee's complete stay. Each individual allocation is recorded separately.

Step 14 – Allocate Overflow Accommodation :
If no suitable contracted room is available for an attendee's complete stay, assign an overflow room at City Stay Margao.
Generate a unique overflow room identifier, such as OVERFLOW-001, and record the guest's full stay. Overflow is used only after the contracted inventory has been considered.

Step 15 – Calculate Overflow Costs :
Calculate the number of nights occupied by each overflow room and aggregate the total overflow room-nights.
Multiply the total room-nights by the configured rate of ₹9,500 per room-night to determine the additional accommodation cost. Contracted rooms are excluded from this cost because they are prepaid.

Step 16 – Build Final Assignment Records :
Combine all successful allocations into a common assignment structure containing the attendee's registration details, assigned hotel, room number, and stay dates.
This unified structure becomes the source for generating the final rooming list and performing validation checks.

Step 17 – Generate Exception Records :
Compare retained registrations and superseded submissions against the final allocation records to identify attendees who were not housed.
Classify records into categories such as SUPERSEDED, EXCLUDED_TEST, and NOT_HOUSED, including the relevant reason wherever available. This ensures that every registration is accounted for.

Step 18 – Validate Final Allocations :
Run ten validation checks covering registration validity, cancellation, superseded submissions, fixed-room assignments, attendee accounting, roommate rules, room capacity, speaker requirements, accessibility, and overflow cost.
Each check returns PASS or FAIL. The final allocation is considered validated when all ten checks pass.

Step 19 – Generate Output Deliverables :
Write the final assignments to rooming_list.csv, unallocated and excluded registrations to exceptions.csv, and hotel utilization and overflow cost information to summary.txt.
Create the output directory automatically if it does not already exist.