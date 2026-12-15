# Requirements

**Legend**
- **Standalone/Dependent:** `S` = Standalone, `D: <x>` = Dependent on `<x>`
- **Priority:** 1 = Low, 5 = High

## 1. Pose Recognition

| ID | Short Description | Status | Developers Assigned | Developers Who Completed | Standalone/Dependent | Priority | Critical/Not Critical |
|---|---|---|---|---|---|---|---|
| **1** | **Pose Recognition** | Complete | [Tuttle](https://github.com/ntuttle22) | [Tuttle](https://github.com/ntuttle22), [Andrii Malakhovtsev](https://github.com/malakhovtsev) | D: Webcam Input | 5 | Critical |
| 1.1 | System shall use a webcam to monitor and track exercises | Complete | [Tuttle](https://github.com/ntuttle22) | [Andrii Malakhovtsev](https://github.com/malakhovtsev), [Tuttle](https://github.com/ntuttle22) | S | 5 | Critical |
| 1.1.1 | System shall store a list of exercises to track | Complete | [Tuttle](https://github.com/ntuttle22) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 4 | Critical |
| 1.1.2 | System shall evaluate exercise repetitions based on form | Complete | [Tuttle](https://github.com/ntuttle22) | [Tuttle](https://github.com/ntuttle22) | D: Needs Pose Library | 4 | — |
| 1.1.3 | System shall determine range-of-motion per rep | Complete | [Tuttle](https://github.com/ntuttle22) | [Tuttle](https://github.com/ntuttle22) | S | 4 | — |
| 1.2 | System shall track workout progress | Complete | [Tuttle](https://github.com/ntuttle22) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 1.2.1 | System shall count the number of reps per set | Complete | [Tuttle](https://github.com/ntuttle22) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | — |
| 1.2.2 | System shall count the number of sets per exercise | Complete | [Tuttle](https://github.com/ntuttle22) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | — |

## 2. Optical Character Recognition

| ID | Short Description | Status | Developers Assigned | Developers Who Completed | Standalone/Dependent | Priority | Critical/Not Critical |
|---|---|---|---|---|---|---|---|
| **2.1** | **Optical Character Recognition** | Complete | [Tuttle](https://github.com/ntuttle22) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | D: Webcam Input | 5 | Critical |
| 2.2 | System shall identify numerical characters visible to the webcam | Complete | [Tuttle](https://github.com/ntuttle22) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | — | 4 | Critical |
| 2.3 | System shall record dumbbell weight based on identified characters | Complete | [Tuttle](https://github.com/ntuttle22) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | — | 4 | Critical |
| 2.x | If OCR fails, user is provided a field for manual entry | Complete | — | [Fern Badenhop](https://github.com/Zxidenbel) | — | — | Critical |

## 3. Desktop App UI

| ID | Short Description | Status | Developers Assigned | Developers Who Completed | Standalone/Dependent | Priority | Critical/Not Critical |
|---|---|---|---|---|---|---|---|
| **3** | **Desktop App UI** | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 3 | Noncritical |
| 3.1 | Application shall provide user a library of exercises available for tracking | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 5 | Critical |
| 3.1.1 | Library shall store a description/illustration of each exercise and instructions on correct form | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | D: Needs Pose Library | 3 | Noncritical |
| 3.2 | Application shall allow the user to plan and set up an explicit exercise routine | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 4 | Noncritical |
| 3.2.1 | Users may specify the order of exercises | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 3 | Noncritical |
| 3.2.2 | Users may choose the number of sets per exercise | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 3 | Noncritical |
| 3.2.3 | Users may set a goal for reps per set | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 3 | Noncritical |
| 3.2.4 | Users may plan duration of rest intervals | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 3 | Noncritical |
| 3.3 | Desktop Environment shows workout session stream | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 5 | Critical |
| 3.3.1 | Workout screen shows maximum range of motion | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | D: Pose Recognition | 5 | Critical |
| 3.3.2 | Workout screen shows reps, sets | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | D: Pose Recognition | 3 | Noncritical |
| 3.3.3 | Workout screen shows timer and rest timer | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 3 | Noncritical |
| 3.4 | Application shall provide admin users an admin panel | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | S | 3 | Critical |
| 3.4.1 | Admin panel shall show a list of all users | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | D: Needs Admin System | 3 | Critical |
| 3.4.2 | Admin panel shall show locked status and unlock button | Complete | [Fern Badenhop](https://github.com/Zxidenbel) | [Fern Badenhop](https://github.com/Zxidenbel) | D: Needs Admin System | 3 | Critical |

## 4. Authentication System

| ID | Short Description | Status | Developers Assigned | Developers Who Completed | Standalone/Dependent | Priority | Critical/Not Critical |
|---|---|---|---|---|---|---|---|
| **4.1** | **Authentication System** | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 4.2 | System shall provide a single login for users and admins | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 4.3 | Username shall be exactly 8 lowercase characters | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 4.4 | Password shall be exactly 12 characters with 1 upper, 1 lower, 1 numeric, 1 special | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 4.5 | After 3 failed login attempts, a given user account shall be locked | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 4.6 | Locked accounts shall require reactivation by an admin | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |

## 5. Local Database

| ID | Short Description | Status | Developers Assigned | Developers Who Completed | Standalone/Dependent | Priority | Critical/Not Critical |
|---|---|---|---|---|---|---|---|
| **5.1** | **Local Database (simple JSONs)** | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 5.2 | Local database stores workout progress | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 5.3 | Fetch to Remote Database (workout progress per user) | Incomplete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | TBD | D: Need Remote Database | 4 | Noncritical |

## 6. Remote Database

| ID | Short Description | Status | Developers Assigned | Developers Who Completed | Standalone/Dependent | Priority | Critical/Not Critical |
|---|---|---|---|---|---|---|---|
| **6.1** | **Remote Database (Probably SQLite)** | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 4 | Noncritical |
| 6.2 | Database stores user account names | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Noncritical |
| 6.3 | Database stores user account passwords | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Noncritical |
| 6.4 | Database stores user account locked status | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Noncritical |
| 6.5 | Database stores "saved workouts" per user | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 2 | Noncritical |

## 7. Admin System

| ID | Short Description | Status | Developers Assigned | Developers Who Completed | Standalone/Dependent | Priority | Critical/Not Critical |
|---|---|---|---|---|---|---|---|
| **7.1** | **Admin System** | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 7.2 | Admins can view a list of all registered user accounts | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 7.3 | Admins can view whether each account is locked | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
| 7.4 | Admins can unlock any account | Complete | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | [Andrii Malakhovtsev](https://github.com/malakhovtsev) | S | 5 | Critical |
