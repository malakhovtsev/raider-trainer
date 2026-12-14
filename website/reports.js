const DEFAULT_ATTENDEES = "Andrii Malakhovtsev, Nathan Tuttle, Fern Badenhop";

const REPORTS = [
    {
        week: "2026-08-31", // the Monday the week starts on
        meetings: 1,
        minutes: 60,
        completed: [
            "Held an introductory team meeting.",
            "Discussed project approaches, including OCR and AprilTags.",
            "Set up development environments and a Python environment.",
            "Researched approaches involved in the project.",
            "Set up the Discord server and GitHub repository.",
            "Started requirements documentation.",
        ],
        planned: [
            "Research project methods and algorithms.",
            "Investigate OCR and pose recognition codebases.",
            "Test OCR and establish feasibility.",
            "Set up the public website repository.",
            "Research and begin the group website content.",
        ],
    },
    {
        week: "2026-09-07",
        meetings: 1,
        minutes: 30,
        attendees: DEFAULT_ATTENDEES,
        completed: [
            'Set up "Requirements_Testing" sheet.',
            'Met around "Requirements_Testing" sheet.',
            'Filled out first phase of the "Requirements_Testing" sheet.',
            "Created a public website repository and hosted initial public facing website on it with GitHub Pages.",
            "Added team section and weekly reports sections to the website.",
            "Worked on website styling for a clean look.",
            "Developed example requirements for core features.",
            "Presented and discussed notes of requirements engineering at team meetings.",
            "Created Use Case Diagram infographic for core feature requirements.",
        ],
        planned: [
            'Continue work on the "Requirements_Testing" sheet.',
            "Look into adding project requirements on the website, pulling information from the requirements sheet.",
            "Expand on Use Case Diagram for more features and users.",
            "Elaborate on requirements for pose recognition and OCR systems.",
            "Test OCR and establish feasibility.",
            'Write "user session" class.',
            "Start software requirements document.",
        ],
    },
    {
        week: "2026-09-14",
        meetings: 1,
        minutes: 60,
        completed: [
            'Created "auth", "pose_track", and "frontend" branches in the project repository.',
            "Created initial validator methods for username and password.",
            "Added timeline items and styling to the team website.",
            "Tested YOLO pre-trained model performance.",
            "Created interface to display OpenCV2 video stream in Qt GUI framework.",
            "Created a new use case diagram using Excalidraw.",
            "Met to complete planned features document and distributed all tasks.",
            "Created hollow login screen, create account screen.",
        ],
        planned: [
            "Have a whiteboard meeting outlining the app, sketching the app, discussing GUI design, and discussing app flow.",
            "Finalize planned features document with every necessary feature claimed.",
            "Look into adding project requirements to the website, possibly synchronizing with online document.",
            "Start on authentication system or local database.",
            "Support multiple video streams and image processing in Qt.",
            "Expand on use case diagram and other development graphics.",
            "Style existing screens to fit sketches.",
            "Create basic icon for application screens.",
            "Create hollow exercise tracking screen to embed video stream.",
            "Start work on a session class for the frontend.",
        ],
    },
    {
        week: "2026-09-21",
        meetings: 1,
        minutes: 120,
        attendees: "9/23 – " + DEFAULT_ATTENDEES,
        image: {
            src: "docs/images/whiteboard-meeting.png",
            alt: "Whiteboard sketches from the team's app-flow and UI planning meeting",
        },
        completed: [
            "Had a collaborative whiteboard meeting to outline the app and to help finalize sub-requirements for the app.",
            "Added whiteboard meeting results to website.",
            "Created a flowchart for the full app functionality.",
            "Finished the requirements sheet, including work commitments and priorities.",
            "Created markdown version of the requirements sheet for GitHub.",
            "Created and assigned GitHub issues and sub-issues for each member based on requirement tasks.",
            "Developed the admin panel screen and workout building screen.",
            "Developed the home screen.",
        ],
        planned: [
            "Start working on sub-issues for the authentication system in a test terminal environment.",
            "Look into adding project requirements on the website, possibly pull some information from the requirements sheet to the website.",
        ],
    },
    {
        week: "2026-09-28",
        meetings: 1,
        minutes: 60,
        attendees: "9/30 – " + DEFAULT_ATTENDEES,
        completed: [
            "Built authentication module with data validation for username and password, locking users on 3 failed login attempts, and an admin panel to unlock them with unit tests.",
            "Spinned up SQLite database to store these accounts and their states.",
            "Built terminal frontend to test and demo Authentication module.",
            "Redirected app flow for frontend.",
            "Implemented YOLO pose tracking in Ultralytics solutions framework.",
            "Applied rep counting logic from AI Gym across 5 exercises: push-up, pull-up, biceps curl, triceps pushdown, lateral row.",
            "Added visual aids to the camera feed using Ultralytics annotator module.",
            "Recorded live-action demos of 5 exercises.",
        ],
        planned: [
            "Start working on workout results storage.",
            "Look into JSON formats for performance results vs workout plans.",
            "Couple CV2 frame delivery into PyQt.",
            "Couple authentication into frontend.",
            "Add exercise library module.",
            "Research methods to improve YOLO's object tracking for humans.",
            "Refactor Ultralytics solution into a custom framework better suited to our use cases.",
            "Implement exercise specific tracking logic.",
            "Complete interface to display webcam feed in Qt graphical framework.",
        ],
    },
    {
        week: "2026-10-05",
        meetings: 1,
        minutes: 45,
        attendees: "10/9 – " + DEFAULT_ATTENDEES,
        image: {
            src: "docs/images/ui-preview.png",
            alt: "Wireframe preview of the workout plan builder UI, with annotations explaining each panel and control",
        },
        completed: [
            "Added workout results saving service, accepting dummy JSON, storage/deletion of them per user, unit tests covering that module.",
            "Added workouts menu to terminal app.",
            "Coupled frontend login screen to auth system.",
            "Created workout screen.",
            "Added cv2 video streaming to workout screen.",
            "Drafted final workout planning screen layout and functionality.",
            'Added basic "exercise info" schema.',
            "Began development of API to support threaded integration of webcam feed and pose tracking module into user interface.",
            "Set up test-driven development workspace for collecting data which constitute workout performance reports.",
        ],
        planned: [
            "Look into potential merge conflicts with Qt frontend.",
            "Refine workouts saving module based on upcoming merge conflict or new JSONs.",
            "Start looking into SRS paper.",
            "Couple pose tracking stream to frontend across threads.",
            "Create workout planning screen to match layout.",
            "Create preset selection screen.",
            "Add OCR readouts and session flow to workout screen.",
            "Finalize JSON format of workout performance reports and generate entries for a few different exercises (push-up, lateral raise, and hollow hold will cover a lot of ground).",
            "Get API running pose tracking instances in the app Workout Screen without blocking the GUI or crashing the camera feed.",
            "Start drafting the SRS document.",
        ],
    },
    {
        week: "2026-10-12",
        meetings: 0,
        minutes: 0,
        attendees: "No meetings this week.",
        completed: [
            "Opened work on workout planning screen module.",
            "Added plan view/reordering interface.",
            "Added details view interface.",
            "Added exercise library view interface.",
            "Designed exercise info schema for workout planning screen.",
            "Prepared APIs for the frontend for each part of the app: workout planning, workout session, saving and displaying workouts for logged users, using dummy values where needed.",
            "Refined the whole repository into a clean structure with each part in its own folder with its own README.",
        ],
        planned: [
            "Connect workout planning interface to session state.",
            "Complete workout planning interface.",
            "Create workout routine display, interface, and timeline system.",
            "Finalize 2/3 semester demo version of the app.",
            "Prepare the demo presentation, divide work.",
            "Start working on SRS, divide work, prepare the draft.",
        ],
    },
    {
        week: "2026-10-19",
        meetings: 2,
        minutes: 100,
        attendees: "10/19 – Andrii Malakhovtsev, Fern Badenhop; 10/22 – Andrii Malakhovtsev, Nathan Tuttle",
        videos: [
            { src: "videos/demo_pushups.mp4", caption: "Push-up pose-tracking demo" },
            { src: "videos/demo_biceps_curl.mp4", caption: "Biceps curl pose-tracking demo" },
        ],
        completed: [
            "Filling multiple sections in SRS.",
            'Flatten all directories in the repository to final "folder = module" look.',
            "Do work on different branches towards finalizing the terminal version of the app and separately on future Qt frontend look.",
        ],
        planned: [
            "Finalize the demo version of the terminal version of the app.",
            "Check-in with Mary with the demo version of the app.",
            "Prepare with a team to demo the app and synchronize our understanding and progress of each other's branches of the app.",
            "Finalize SRS document.",
        ],
    },
    {
        week: "2026-10-26",
        meetings: 1,
        minutes: 60,
        attendees: "10/27 – Andrii Malakhovtsev, Nathan Tuttle, Fern Badenhop (1 hour before the demo)",
        completed: [
            "Added and merged final required features for terminal app: webcam, OCR reading, documentation.",
            "Prepared and presented the terminal demo version of the app.",
            "Drafted SRS.",
        ],
        planned: [
            "Prepare for SRS demo by filling out the sections lacking.",
            "Meet with team members before the presentation and finalize the SRS.",
            "Continue working on final app polishing.",
        ],
    },
    {
        week: "2026-11-02",
        meetings: 1,
        minutes: 60,
        attendees: "11/5 – Andrii Malakhovtsev, Fern Badenhop (time combined both pre-Mary feedback + during)",
        completed: [
            "Demo'd the SRS with Mary, took the feedback and put it in the comments on the document.",
            "Put the feedback on Discord for other members to consider and start looking into.",
        ],
        planned: [
            "Continue filling out SRS with feedback provided by Mary.",
            "Continue working on Qt frontend of the app.",
            "Continue working on final app polishing, possibly by finding holes during the filling out of SRS.",
        ],
    },
    {
        week: "2026-11-09",
        meetings: 0,
        minutes: 0,
        attendees: "No meetings this week.",
        completed: [
            "Filled out the Requirements tab on Requirements sheet up to current progress on the main branch.",
            "Filled out Testing tab of the Requirements sheets, got all the tests from the code into the table, created IDs for them, assigned each to the Requirement ID from original Requirements tab.",
            "Started work on new functional-based Qt branch up-to-date with main.",
            "Completed home screen, login screen, create account screen, with auth-service functionality.",
            "Developed modules to simplify the specification and display of menu widgets with functional programming principles.",
        ],
        planned: [
            "Continue filling out SRS with feedback provided by Mary.",
            "Continue working on final app polishing, possibly by finding holes during the filling out of SRS.",
            "Complete Qt workout planning screen based on terminal frontend workout planning.",
            "Complete Qt workout screen.",
            "Complete Qt weight recognition routine.",
        ],
    },
    {
        week: "2026-11-16",
        completed: [
            "Completed the Qt workout planning screen and its associated sub-presets on the new Qt branch.",
            "Added GUI styling and increased font size on the new Qt branch.",
            "Fixed crashes on the new Qt branch.",
            "Filled out the app website with reports per week.",
            "Filled out current requirements: what and who made each part of the app.",
            "Added the final description of the app to the website.",
        ],
        planned: [
            "Complete the Qt workout screen.",
            "Complete the Qt weight recognition routine.",
            "Add entries to the SRS revision history to reflect changes made after the SRS demo.",
            "Create a commit log as per requirements.",
            "Continue filling out the SRS with feedback provided by Mary.",
            "Continue working on final app polishing, possibly by finding holes during the filling out of the SRS.",
        ],
    },
    {
        week: "2026-11-23",
        image: {
            src: "docs/images/qt-debugging.png",
            alt: "Debugging the Qt workout screen in VS Code, with a pushup set overlay and reps-remaining counter showing over a magenta missing-texture placeholder for the camera feed",
        },
        completed: [
            "Created a commit log for each member.",
            "Created a new workout loading screen that loads the camera and OCR.",
            "Created new workout and post-workout screens.",
            "Added performance report viewing.",
            "Created a new saved workouts menu.",
            "Tested and rebuilt OCR interaction in the GUI.",
            "Added instruction images to workout sessions in the GUI.",
            "Tested and verified pose tracking in the GUI.",
            "Verified GUI branch readiness for the demo and merged it to main.",
            "Completed the other remaining incomplete Desktop App GUI requirements.",
            "Finished the upper-body exercise trackers.",
            "Added the lateral raise exercise.",
            "Updated webcam trackers so each exercise accurately tracks using the correct tracking method.",
            "Updated the website to reflect current requirements covered by the newest commits.",
            "Added some additional styling to the website, specifically a background image for the header.",
        ],
        planned: [
            "Verify SRS content readiness.",
            "Update the SRS interfaces section.",
            "Follow notes from the SRS demo to revise the SRS before turning it in.",
            "Add executables of the app to GitHub releases.",
            "Adjust Test IDs to Requirements IDs according to updated requirements.",
            "Organize materials for the project demo.",
        ],
    },
    {
        week: "2026-11-30",
        meetings: 1,
        minutes: 60,
        attendees: "12/3 – Andrii Malakhovtsev, Nathan Tuttle, Fern Badenhop (1 hour before the demo)",
        completed: [
            "Finished Qt version of the app.",
            "Gave the final demo presentation of the Raider Trainer app.",
            "Did general filling out of the SRS.",
            "Adjusted Test IDs to Requirements IDs according to updated requirements.",
        ],
        planned: [
            "Finish filling out the SRS.",
            "Prepare the repository for a portfolio look by open-sourcing it, removing extra branches, moving website files to a single repository, and removing extra rogue GitHub issues.",
            "Add executables of the app to GitHub releases.",
        ],
    },
];

function makeElement(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
}

function list(items) {
    const ul = makeElement("ul");
    items.forEach((item) => ul.append(makeElement("li", "", item)));
    return ul;
}

function block(title, items) {
    const section = makeElement("section", "report-block");
    section.append(makeElement("h4", "", title), list(items));
    return section;
}

function meta(label, value) {
    const div = makeElement("div");
    div.append(makeElement("span", "meta-label", label), makeElement("strong", "", value));
    return div;
}

function renderReport(report) {
    const [y, m, d] = report.week.split("-").map(Number);
    const date = new Date(y, m - 1, d);

    const entry = makeElement("div", "timeline-entry");

    const dot = makeElement("div", "timeline-dot");
    const year = makeElement("div", "timeline-date", date.toLocaleDateString("en-US", { month: "short", day: "numeric" }));
    year.append(makeElement("small", "", String(y)));

    const article = makeElement("article", "report");

    if (report.meetings) {
        const metaBar = makeElement("div", "report-meta");
        metaBar.setAttribute("aria-label", "Report details");
        const count = `${report.meetings} meeting${report.meetings === 1 ? "" : "s"} / ${report.minutes} min`;
        metaBar.append(meta("Meetings", count), meta("Meeting attendees", report.attendees || DEFAULT_ATTENDEES));
        article.append(metaBar);
    }

    if (report.image) {
        const img = makeElement("img", "report-image");
        img.src = report.image.src;
        img.alt = report.image.alt;
        img.loading = "lazy";
        article.append(img);
    }

    if (report.videos && report.videos.length) {
        const videoGrid = makeElement("div", "report-videos");
        report.videos.forEach((v) => {
            const figure = makeElement("figure", "report-video");
            const video = makeElement("video");
            video.src = v.src;
            video.controls = true;
            video.preload = "metadata";
            figure.append(video);
            if (v.caption) figure.append(makeElement("figcaption", "", v.caption));
            videoGrid.append(figure);
        });
        article.append(videoGrid);
    }

    if (report.completed && report.planned) {
        const grid = makeElement("div", "report-grid");
        grid.append(block("Work completed", report.completed), block("Planned for next week", report.planned));
        article.append(grid);
    } else {
        article.append(makeElement("p", "report-pending", "Full report coming soon."));
    }

    entry.append(dot, year, article);
    return entry;
}

const container = document.getElementById("reports");
if (container) {
    const sorted = [...REPORTS].sort((a, b) => b.week.localeCompare(a.week));
    container.append(makeElement("div", "timeline-spine"));
    const entries = makeElement("div", "timeline-entries");
    sorted.forEach((report) => entries.append(renderReport(report)));
    container.append(entries);
}
