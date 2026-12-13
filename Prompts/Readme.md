# AI Usage — Development Prompts

## AI Tool Used

- ChatGPT

## 1. Requirement Analysis and Planning

1. Analyse the assignment requirements and identify all mandatory backend, frontend, authentication, and business logic requirements.
2. Create an implementation roadmap that prioritizes required features and avoids unnecessary functionality.
3. Identify the important business rules that must be covered by automated tests.

## 2. Backend Development

5. Implement user registration with appropriate validation and secure password handling.
6. Implement JWT authentication, login, and token refresh endpoints.
7. Design the Event model with the required fields and validation.
8. Implement event listing, searching, and category filtering.
9. Restrict event creation, updating, deletion, and seat management to administrators.
10. Implement ticket booking with validation for ticket quantities and available seats.
11. Ensure failed bookings do not modify event seat availability.
12. Implement booking cancellation with ownership validation and restoration of available seats.
13. Prevent bookings and cancellations after the event start time.

## 3. **Backend Testing and Validation**

15. Write tests for registration, authentication, and permission validation before implementing the corresponding functionality.
16. Identify edge cases for event management and ticket booking.
17. Write tests to verify that concurrent or invalid booking operations do not cause incorrect seat availability.
18. Review failing pytest output and identify the actual cause before suggesting a fix.
19. Verify that the implementation satisfies the tests without weakening the assertions.

## 4. Frontend Development

21. Help me implement the React frontend using the existing Django REST API.
22. Implement registration and login interfaces with JWT authentication.
23. Implement the upcoming events page with searching and category filtering.
24. Implement the ticket booking interface with quantity selection and booking confirmation.
25. Implement the My Bookings page with cancellation functionality.
26. Implement the administrator interface for creating, updating, deleting events, and adding seats.
27. Implement Axios interceptors for attaching access tokens and refreshing expired tokens.
28. Add essential frontend tests for important application flows and API authentication behavior.

## 5. Testing and Debugging

29. Analyse the test failure and explain its root cause before providing the code fix.
30. Review the backend test suite and identify missing business logic edge cases.
31. Help me resolve frontend test failures while keeping the tests meaningful.
32. Verify that backend and frontend tests pass after implementation changes.
33. Review the project for missing requirements and incomplete functionality.

## 6. Final Documentation

34. Prepare a professional README with installation, execution, API, and testing instructions.
35. Help me prepare the final project submission checklist and document my AI usage.

## How AI Was Used

ChatGPT was used as a development assistant for requirement analysis, implementation planning, backend and frontend development, test-driven development, debugging, and documentation.

Code suggestions were reviewed and integrated into the project, and implementation changes were verified through automated tests.
