# Simplified Data Flow: Tandikan Enrollment System

This document explains how data moves through the system during the enrollment process in simple terms.

### 1. The Setup (The Menu)
*   **Who:** The Registrar.
*   **Action:** They enter the list of available subjects and class schedules into the system.
*   **Data Flow:** `Subject Info` + `Time/Room` → **Database**.
*   *Analogy:* Like a restaurant printing the menu for the day.

### 2. The Selection (The Order)
*   **Who:** The Student.
*   **Action:** The student logs in, sees the available classes, and picks what they want to take.
*   **Data Flow:** `Student's Choice` → **System Validation** (Checks for conflicts) → **Saved as "Pending Enrollment"**.
*   *Analogy:* The customer writing down their order.

### 3. The Calculation (The Bill)
*   **Who:** The System (Automatic).
*   **Action:** As soon as the student picks classes, the system counts the units and calculates the fee.
*   **Data Flow:** `Enrolled Subjects` × `Price per Unit` = **Assessment Record**.
*   *Analogy:* The waiter giving you the bill based on what you ordered.

### 4. The Confirmation (The Payment)
*   **Who:** The Cashier.
*   **Action:** The student pays, and the cashier records it in the system. The cashier then clicks "Validate".
*   **Data Flow:** `Payment Details` → **Enrollment Status changes to "Validated"**.
*   *Analogy:* Paying the cashier and getting your receipt stamped.

### 5. The Result (The Class List)
*   **Who:** The Teacher & Student.
*   **Action:**
    *   The **Student** can now print their Certificate of Registration (COR).
    *   The **Teacher** sees the student's name appear on their official class list.
*   *Analogy:* The kitchen gets the order ticket, and you get your food.
