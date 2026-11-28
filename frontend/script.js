"use strict";
const API_BASE_URL = "https://civicsolve-backend-ix6c.onrender.com/";

/* =========================================================
   CIVICSOLVE — FRONTEND APPLICATION
   Demo storage: browser localStorage
   ========================================================= */

const STORAGE_KEYS = {
    problems: "civicsolve_problems_v1",
    votes: "civicsolve_votes_v1"
};

const IMAGE_MAX_BYTES = 3 * 1024 * 1024;

const ALLOWED_IMAGE_TYPES = [
    "image/jpeg",
    "image/png",
    "image/webp"
];

/* =========================================================
   DEMONSTRATION DATA
   ========================================================= */

const DEMO_PROBLEMS = [
    {
        id: "demo-101",
        title: "Improper Waste Disposal Near the Public Park",
        description:
            "Waste is frequently left near the public park. " +
            "The area needs better waste collection and awareness " +
            "to help keep the surroundings clean and usable.",
        category: "Environment",
        location: "Community Park",
        status: "In Progress",
        votes: 18,
        createdAt: "2026-10-24T09:00:00.000Z",
        demo: true
    },
    {
        id: "demo-102",
        title: "Damaged Road Surface Near the Bus Stop",
        description:
            "The road surface near the local bus stop needs attention. " +
            "A review of the damaged section could help identify " +
            "appropriate repair and maintenance measures.",
        category: "Transportation",
        location: "Central Bus Stop",
        status: "Pending",
        votes: 27,
        createdAt: "2026-10-26T10:30:00.000Z",
        demo: true
    },
    {
        id: "demo-103",
        title: "Limited Access to Library Study Facilities",
        description:
            "Students need more convenient access to quiet study areas " +
            "and learning resources. Reviewing opening hours and " +
            "available seating may help improve the experience.",
        category: "Education",
        location: "College Campus",
        status: "Resolved",
        votes: 14,
        createdAt: "2026-10-21T12:00:00.000Z",
        demo: true
    },
    {
        id: "demo-104",
        title: "Need for Better Drinking Water Facilities",
        description:
            "The available drinking water facilities may not be sufficient " +
            "during busy hours. An assessment of availability, maintenance " +
            "and accessibility could help identify improvements.",
        category: "Water & Sanitation",
        location: "Community Centre",
        status: "Pending",
        votes: 31,
        createdAt: "2026-10-28T08:15:00.000Z",
        demo: true
    },
    {
        id: "demo-105",
        title: "Improving Access to Primary Healthcare",
        description:
            "Residents would benefit from clearer information about nearby " +
            "healthcare facilities, available services and community " +
            "health awareness programmes.",
        category: "Healthcare",
        location: "Neighbourhood Centre",
        status: "In Progress",
        votes: 12,
        createdAt: "2026-10-29T11:00:00.000Z",
        demo: true
    },
    {
        id: "demo-106",
        title: "Better Lighting Around Shared Public Spaces",
        description:
            "Some shared public areas may benefit from a lighting review. " +
            "Assessing existing lights and maintenance requirements " +
            "could help improve accessibility after dark.",
        category: "Public Safety",
        location: "Community Square",
        status: "Pending",
        votes: 22,
        createdAt: "2026-10-30T07:30:00.000Z",
        demo: true
    }
];

/* =========================================================
   SAFE BROWSER STORAGE
   ========================================================= */

function readJSON(key, fallback) {
    try {
        const raw = localStorage.getItem(key);

        if (raw === null) {
            return fallback;
        }

        return JSON.parse(raw);
    } catch (error) {
        console.warn("Unable to read browser storage:", error);
        return fallback;
    }
}

function writeJSON(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
        return true;
    } catch (error) {
        console.error("Unable to save browser storage:", error);
        return false;
    }
}

function initializeProblems() {
    const existing = readJSON(STORAGE_KEYS.problems, null);

    if (!Array.isArray(existing)) {
        writeJSON(STORAGE_KEYS.problems, DEMO_PROBLEMS);
    }
}

function getProblems() {
    const problems = readJSON(STORAGE_KEYS.problems, []);

    return Array.isArray(problems) ? problems : [];
}

function saveProblems(problems) {
    return writeJSON(STORAGE_KEYS.problems, problems);
}

function getVotes() {
    const votes = readJSON(STORAGE_KEYS.votes, []);

    return Array.isArray(votes) ? votes : [];
}

function saveVotes(votes) {
    return writeJSON(STORAGE_KEYS.votes, votes);
}

/* =========================================================
   GENERAL UTILITIES
   ========================================================= */

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, function (character) {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[character];
    });
}

function formatDate(value) {
    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return "Date unavailable";
    }

    return new Intl.DateTimeFormat("en", {
        day: "numeric",
        month: "short",
        year: "numeric"
    }).format(date);
}

function getStatusClass(status) {
    if (status === "Resolved") {
        return "status-resolved";
    }

    if (status === "In Progress") {
        return "status-progress";
    }

    return "status-pending";
}

function getCurrentPage() {
    return document.body.dataset.page || "";
}

/* =========================================================
   MOBILE NAVIGATION
   ========================================================= */
function updateAuthNavigation() {
    const nav = document.getElementById("mainNav");

    if (!nav) return;

    nav.querySelectorAll(".auth-nav-item").forEach(item => item.remove());

    const token = localStorage.getItem("civicsolve_access_token");
    const userData = localStorage.getItem("civicsolve_user");

    let user = null;

    try {
        user = userData ? JSON.parse(userData) : null;
    } catch (error) {
        console.error("User data error:", error);
    }

    if (token && user) {
        const welcome = document.createElement("span");
        welcome.className = "nav-link auth-nav-item";
        welcome.textContent = `Welcome, ${user.name || user.username || "User"}`;

        const logout = document.createElement("a");
        logout.href = "#";
        logout.className = "nav-link auth-nav-item";
        logout.textContent = "Logout";

        logout.addEventListener("click", function (event) {
            event.preventDefault();

            localStorage.removeItem("civicsolve_access_token");
            localStorage.removeItem("civicsolve_user");

            window.location.href = "login.html";
        });

        nav.append(welcome, logout);

    } else {
        const login = document.createElement("a");
        login.href = "login.html";
        login.className = "nav-link auth-nav-item";
        login.textContent = "Login / Register";

        nav.appendChild(login);
    }
}

function initializeNavigation() {
    const menuToggle = document.getElementById("menuToggle");
    const mainNav = document.getElementById("mainNav");

    if (!menuToggle || !mainNav) {
        return;
    }

    menuToggle.addEventListener("click", function () {
        const isOpen = mainNav.classList.toggle("open");

        menuToggle.setAttribute(
            "aria-expanded",
            String(isOpen)
        );
    });

    mainNav.querySelectorAll("a").forEach(function (link) {
        link.addEventListener("click", function () {
            mainNav.classList.remove("open");
            menuToggle.setAttribute("aria-expanded", "false");
        });
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            mainNav.classList.remove("open");
            menuToggle.setAttribute("aria-expanded", "false");
        }
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth > 820) {
            mainNav.classList.remove("open");
            menuToggle.setAttribute("aria-expanded", "false");
        }
    });
}

/* =========================================================
   HOME PAGE STATISTICS
   ========================================================= */

function updateHomeStatistics() {
    const totalElement = document.getElementById("homeTotal");
    const progressElement = document.getElementById("homeProgress");
    const resolvedElement = document.getElementById("homeResolved");

    if (!totalElement || !progressElement || !resolvedElement) {
        return;
    }

    const problems = getProblems();

    const inProgress = problems.filter(function (problem) {
        return problem.status === "In Progress";
    }).length;

    const resolved = problems.filter(function (problem) {
        return problem.status === "Resolved";
    }).length;

    totalElement.textContent = problems.length;
    progressElement.textContent = inProgress;
    resolvedElement.textContent = resolved;
}

/* =========================================================
   REPORT FORM: CHARACTER COUNTERS
   ========================================================= */

function initializeCharacterCounter(inputId, counterId, maxLength) {
    const input = document.getElementById(inputId);
    const counter = document.getElementById(counterId);

    if (!input || !counter) {
        return;
    }

    function updateCounter() {
        counter.textContent = `${input.value.length} / ${maxLength}`;
    }

    input.addEventListener("input", updateCounter);

    updateCounter();
}

/* =========================================================
   REPORT FORM: IMAGE PREVIEW
   ========================================================= */

let selectedImageData = "";
let activeImageURL = "";

function initializeImagePreview() {
    const imageInput = document.getElementById("problemImage");
    const preview = document.getElementById("imagePreview");

    if (!imageInput || !preview) {
        return;
    }

    imageInput.addEventListener("change", function () {
        selectedImageData = "";

        if (activeImageURL) {
            URL.revokeObjectURL(activeImageURL);
            activeImageURL = "";
        }

        preview.replaceChildren();
        preview.hidden = true;

        const file = imageInput.files?.[0];

        if (!file) {
            return;
        }

        if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
            showFormMessage(
                "Please select a JPG, PNG or WEBP image.",
                true
            );

            imageInput.value = "";
            return;
        }

        if (file.size > IMAGE_MAX_BYTES) {
            showFormMessage(
                "The image is too large. Please choose an image smaller than 3 MB.",
                true
            );

            imageInput.value = "";
            return;
        }

        activeImageURL = URL.createObjectURL(file);

        const image = document.createElement("img");
        image.src = activeImageURL;
        image.alt = "Preview of selected supporting image";

        const fileName = document.createElement("p");
        fileName.textContent =
            `${file.name} · ${(file.size / 1024).toFixed(0)} KB`;

        preview.append(image, fileName);
        preview.hidden = false;

        showFormMessage("", false);
    });
}

/* =========================================================
   REPORT FORM: STATUS MESSAGE
   ========================================================= */

function showFormMessage(message, isError) {
    const messageElement = document.getElementById("formMessage");

    if (!messageElement) {
        return;
    }

    messageElement.textContent = message;
    messageElement.classList.toggle("error", Boolean(isError));
    messageElement.hidden = !message;
}


/* =========================================================
   CIVICSOLVE AI — PROBLEM ANALYSIS
   ========================================================= */

function initializeAIAnalysis() {

    const analyzeButton = document.getElementById("analyzeProblemBtn");
    const descriptionInput = document.getElementById("description");
    const categoryInput = document.getElementById("category");
    const resultBox = document.getElementById("aiAnalysisResult");

    if (!analyzeButton || !descriptionInput || !resultBox) {
        return;
    }

    analyzeButton.addEventListener("click", async function () {

        const description = descriptionInput.value.trim();

        resultBox.replaceChildren();
        resultBox.hidden = true;

        if (description.length < 10) {
            resultBox.textContent =
                "Please enter at least 10 characters in the problem description.";

            resultBox.hidden = false;
            return;
        }

        const token = localStorage.getItem("civicsolve_access_token");

        if (!token) {
            resultBox.textContent =
                "Please login before using the CivicSolve AI Assistant.";

            resultBox.hidden = false;
            return;
        }

        analyzeButton.disabled = true;
        analyzeButton.textContent = "Analyzing your problem...";

        resultBox.textContent = "CivicSolve AI is analyzing your report...";
        resultBox.hidden = false;

        try {

            const response = await fetch(
                API_BASE_URL + "api/ai/analyze",
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "Authorization": `Bearer ${token}`
                    },
                    body: JSON.stringify({
                        description: description
                    })
                }
            );

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(
                    result.error || "AI analysis is temporarily unavailable."
                );
            }

            const data = result.data;

            resultBox.replaceChildren();

            const heading = document.createElement("h3");
            heading.textContent = "AI Analysis Results";

            const category = document.createElement("p");
            category.textContent = `Suggested Category: ${data.category}`;

            const summaryHeading = document.createElement("strong");
            summaryHeading.textContent = "Problem Summary";

            const summary = document.createElement("p");
            summary.textContent = data.summary;

            const solutionsHeading = document.createElement("strong");
            solutionsHeading.textContent = "Suggested Solutions";

            const solutionsList = document.createElement("ul");

            data.solutions.forEach(function (solution) {
                const item = document.createElement("li");
                item.textContent = solution;
                solutionsList.appendChild(item);
            });

            const keywordsHeading = document.createElement("strong");
            keywordsHeading.textContent = "Important Keywords";

            const keywords = document.createElement("p");
            keywords.textContent = Array.isArray(data.keywords)
                ? data.keywords.join(", ")
                : "";

            resultBox.append(
                heading,
                category,
                summaryHeading,
                summary,
                solutionsHeading,
                solutionsList,
                keywordsHeading,
                keywords
            );

            // Map AI categories to the available form categories.
            const categoryMap = {
                "Environment": "Environment",
                "Water Supply": "Water & Sanitation",
                "Sanitation": "Water & Sanitation",
                "Roads and Transportation": "Transportation",
                "Transportation": "Transportation",
                "Electricity": "Other",
                "Public Safety": "Public Safety",
                "Other": "Other"
            };

            const suggestedCategory = categoryMap[data.category];

            if (suggestedCategory && categoryInput) {
                categoryInput.value = suggestedCategory;
            }

        } catch (error) {

            console.error("CivicSolve AI Error:", error);

            resultBox.textContent =
                "AI analysis is temporarily unavailable. " +
                "You can still submit your report normally.";

        } finally {

            analyzeButton.disabled = false;
            analyzeButton.textContent = "✦ Analyze with AI";

        }
    });
}


/* =========================================================
   REPORT FORM: SUBMISSION
   ========================================================= */


async function initializeReportForm() {

    const form = document.getElementById("problemForm");

    if (!form) {
        return;
    }

    initializeCharacterCounter("problemTitle", "titleCount", 100);
    initializeCharacterCounter("description", "descriptionCount", 1500);
    initializeImagePreview();
    initializeAIAnalysis();

    form.addEventListener("submit", async function (event) {

        event.preventDefault();

        showFormMessage("", false);

        if (!form.reportValidity()) {
            return;
        }

        const token = localStorage.getItem("civicsolve_access_token");

        if (!token) {
            showFormMessage("Please login before submitting a problem report.", true);
            return;
        }

        const titleInput = document.getElementById("problemTitle");
        const descriptionInput = document.getElementById("description");
        const categoryInput = document.getElementById("category");
        const locationInput = document.getElementById("location");
        const imageInput = document.getElementById("problemImage");

        const title = titleInput.value.trim();
        const description = descriptionInput.value.trim();
        const category = categoryInput.value;
        const location = locationInput.value.trim();

        if (title.length < 5) {
            showFormMessage(
                "Please enter a more descriptive title (at least 5 characters).",
                true
            );
            titleInput.focus();
            return;
        }

        if (description.length < 20) {
            showFormMessage(
                "Please describe the problem in at least 20 characters.",
                true
            );
            descriptionInput.focus();
            return;
        }

        if (!category) {
            showFormMessage("Please select a problem category.", true);
            categoryInput.focus();
            return;
        }

        if (location.length < 2) {
            showFormMessage("Please enter a general location.", true);
            locationInput.focus();
            return;
        }

        const imageFile = imageInput?.files?.[0];

        if (imageFile) {

            if (!ALLOWED_IMAGE_TYPES.includes(imageFile.type)) {
                showFormMessage("Please choose a JPG, PNG or WEBP image.", true);
                return;
            }

            if (imageFile.size > IMAGE_MAX_BYTES) {
                showFormMessage("Please choose an image smaller than 3 MB.", true);
                return;
            }
        }

        const formData = new FormData();

        formData.append("title", title);
        formData.append("description", description);
        formData.append("category", category);
        formData.append("location", location);

        if (imageFile) {
            formData.append("image", imageFile);
        }

        try {

            showFormMessage("Submitting your report...", false);

            const response = await fetch(
                API_BASE_URL + "api/problems",
                {
                    method: "POST",
                    headers: {
                        "Authorization": `Bearer ${token}`
                    },
                    body: formData
                }
            );

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(
                    result.error || "Unable to submit your report."
                );
            }

            form.reset();

            selectedImageData = "";

            if (activeImageURL) {
                URL.revokeObjectURL(activeImageURL);
                activeImageURL = "";
            }

            const preview = document.getElementById("imagePreview");

            if (preview) {
                preview.replaceChildren();
                preview.hidden = true;
            }

            await loadProblemsFromAPI();

            updateHomeStatistics();

            setTimeout(function () {
                showFormMessage(
                    "Your problem report has been submitted successfully and saved to the database!",
                    false
                );
            }, 0);

        } catch (error) {

            console.error("Problem submission error:", error);

            showFormMessage(error.message, true);
        }
    });

    form.addEventListener("reset", function () {

        window.setTimeout(function () {

            showFormMessage("", false);

            selectedImageData = "";

            if (activeImageURL) {
                URL.revokeObjectURL(activeImageURL);
                activeImageURL = "";
            }

            const preview = document.getElementById("imagePreview");

            if (preview) {
                preview.replaceChildren();
                preview.hidden = true;
            }

            initializeCharacterCounter("problemTitle", "titleCount", 100);
            initializeCharacterCounter("description", "descriptionCount", 1500);

        }, 0);
    });
}


/* =========================================================
   EXPLORE PAGE: VOTING
   ========================================================= */


/* =========================================================
   EXPLORE PAGE: VOTING
   ========================================================= */

function hasVoted(problemId) {
    return getVotes().includes(problemId);
}

async function submitVote(problemId) {
    const token = localStorage.getItem("civicsolve_access_token");

    if (!token) {
        alert("Please login to support this challenge.");
        return;
    }

    try {
        const response = await fetch(
            `${API_BASE_URL}api/problems/${problemId}/vote`,
            {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            }
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.error || "Unable to record your vote.");
        }

        const problems = getProblems();

        const problem = problems.find(function (item) {
            return String(item.id) === String(problemId);
        });

        if (problem) {
            problem.votes = result.total_votes;
            saveProblems(problems);
        }

        const votes = getVotes();

        if (!votes.map(String).includes(String(problemId))) {
            saveVotes([...votes, String(problemId)]);
        }

        renderChallenges();
        updateHomeStatistics();

        alert("Your vote has been recorded successfully!");

    } catch (error) {
        alert(error.message);
    }
}



/* =========================================================
   EXPLORE PAGE: CREATE SAFE CHALLENGE CARDS
   ========================================================= */


function createChallengeCard(problem) {

    const card = document.createElement("article");

    card.className = "challenge-card";

    const status = ["Pending", "In Progress", "Resolved"].includes(problem.status)
        ? problem.status
        : "Pending";

    const category = escapeHTML(problem.category);
    const title = escapeHTML(problem.title);
    const description = escapeHTML(problem.description);
    const location = escapeHTML(problem.location);

    const statusClass = getStatusClass(status);
    const date = formatDate(problem.createdAt);

    const votes = Math.max(0, Number(problem.votes) || 0);
    const voted = hasVoted(problem.id);

    const imageHTML = problem.imageUrl
        ? `
            <div class="challenge-card-image">
                <img
                    src="${escapeHTML(problem.imageUrl)}"
                    alt="${title}"
                    style="width:100%; height:200px; object-fit:cover; border-radius:10px;"
                    onerror="this.parentElement.style.display='none';"
                >
            </div>
        `
        : "";

    card.innerHTML = `
        <div class="challenge-card-top">
            <span class="category-badge">${category}</span>

            <span class="status-badge ${statusClass}">
                ${escapeHTML(status)}
            </span>
        </div>

        ${imageHTML}

        <h3>${title}</h3>

        <p class="challenge-description">${description}</p>

        <div class="challenge-meta">
            <span><span aria-hidden="true">⌖</span> ${location}</span>
            <span><span aria-hidden="true">◷</span> ${escapeHTML(date)}</span>
        </div>

        <div class="challenge-card-divider"></div>

        <div class="challenge-card-footer">
            <button
                type="button"
                class="vote-button ${voted ? "voted" : ""}"
                data-vote-id="${escapeHTML(problem.id)}"
                aria-pressed="${voted}"
                aria-label="${voted ? "Remove support from" : "Support"} ${title}"
            >
                <span aria-hidden="true">${voted ? "♥" : "♡"}</span>
                ${votes} ${votes === 1 ? "support" : "supports"}
            </button>

            <a
                class="view-detail"
                href="problem.html?id=${encodeURIComponent(problem.id)}"
                aria-label="View details of ${title}"
            >
                View Details ↗
            </a>

            <a
                class="view-detail"
                href="report.html"
                aria-label="Report another problem"
            >
                Contribute an idea ↗
            </a>
        </div>
    `;

    return card;
}


/* =========================================================
   EXPLORE PAGE: FILTERING & SORTING
   ========================================================= */

function getFilteredProblems() {
    const searchInput = document.getElementById("searchInput");
    const categoryFilter = document.getElementById("categoryFilter");
    const statusFilter = document.getElementById("statusFilter");
    const sortFilter = document.getElementById("sortFilter");

    const searchTerm = (searchInput?.value || "")
        .trim()
        .toLowerCase();

    const category = categoryFilter?.value || "all";
    const status = statusFilter?.value || "all";
    const sort = sortFilter?.value || "newest";

    let problems = getProblems();

    problems = problems.filter(function (problem) {
        const searchableText = [
            problem.title,
            problem.description,
            problem.location,
            problem.category
        ].join(" ").toLowerCase();

        const matchesSearch = searchableText.includes(searchTerm);

        const matchesCategory =
            category === "all" || problem.category === category;

        const matchesStatus =
            status === "all" || problem.status === status;

        return matchesSearch && matchesCategory && matchesStatus;
    });

    problems.sort(function (a, b) {
        if (sort === "votes") {
            return (Number(b.votes) || 0) - (Number(a.votes) || 0);
        }

        const dateA = new Date(a.createdAt).getTime() || 0;
        const dateB = new Date(b.createdAt).getTime() || 0;

        if (sort === "oldest") {
            return dateA - dateB;
        }

        return dateB - dateA;
    });

    return problems;
}

function renderChallenges() {
    const grid = document.getElementById("challengeGrid");
    const emptyState = document.getElementById("emptyState");
    const resultCount = document.getElementById("resultCount");

    if (!grid || !emptyState || !resultCount) {
        return;
    }

    const problems = getFilteredProblems();

    grid.replaceChildren();

    problems.forEach(function (problem) {
        grid.appendChild(createChallengeCard(problem));
    });

    const count = problems.length;

    resultCount.textContent =
        `${count} ${count === 1 ? "challenge" : "challenges"}`;

    grid.hidden = count === 0;
    emptyState.hidden = count !== 0;
}

/* =========================================================
   EXPLORE PAGE: INITIALIZATION
   ========================================================= */

function initializeExplorePage() {
    const searchInput = document.getElementById("searchInput");
    const categoryFilter = document.getElementById("categoryFilter");
    const statusFilter = document.getElementById("statusFilter");
    const sortFilter = document.getElementById("sortFilter");
    const clearFilters = document.getElementById("clearFilters");
    const emptyReset = document.getElementById("emptyReset");
    const challengeGrid = document.getElementById("challengeGrid");

    if (!challengeGrid) {
        return;
    }

    [searchInput, categoryFilter, statusFilter, sortFilter].forEach(
        function (element) {
            if (element) {
                element.addEventListener("input", renderChallenges);
                element.addEventListener("change", renderChallenges);
            }
        }
    );

    function resetFilters() {
        if (searchInput) {
            searchInput.value = "";
        }

        if (categoryFilter) {
            categoryFilter.value = "all";
        }

        if (statusFilter) {
            statusFilter.value = "all";
        }

        if (sortFilter) {
            sortFilter.value = "newest";
        }

        renderChallenges();
    }

    clearFilters?.addEventListener("click", resetFilters);
    emptyReset?.addEventListener("click", resetFilters);

    challengeGrid.addEventListener("click", function (event) {
        const voteButton = event.target.closest("[data-vote-id]");

        if (!voteButton) {
            return;
        }

        submitVote(voteButton.dataset.voteId);
    });

    renderChallenges();
}



async function loadProblemsFromAPI() {

    try {

        const response = await fetch(
            API_BASE_URL + "api/problems"
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error("Unable to load community challenges.");
        }

        const databaseProblems = result.problems.map(function (problem) {

            return {
                id: String(problem.problem_id),
                title: problem.title,
                description: problem.description,
                category: problem.category,
                location: problem.location,
                status: problem.status,
                votes: Number(problem.votes || 0),
                createdAt: problem.created_at,

                // Uploaded image URL
                imageUrl: problem.image_url || null,

                demo: false
            };

        });

        saveProblems(databaseProblems);

        console.log(
            "Challenges loaded from database:",
            databaseProblems
        );

    } catch (error) {

        console.error("Backend connection error:", error);

    }
}


/* =========================================================
   APPLICATION INITIALIZATION
   ========================================================= */


document.addEventListener("DOMContentLoaded", async function () {
    initializeProblems();
    initializeNavigation();
    updateAuthNavigation();
    updateHomeStatistics();

    const page = getCurrentPage();

    if (page === "report") {
        initializeReportForm();
    }

    if (page === "explore") {
        await loadProblemsFromAPI();
        initializeExplorePage();
    }

    if (page === "problem") {
        initializeProblemDetailsPage();
    }

    if (page === "login") {
        initializeAuthPage();
    }
});




/* =========================================================
   LOGIN AND REGISTRATION PAGE
   ========================================================= */


/* =========================================================
   LOGIN AND REGISTRATION WITH FLASK BACKEND
   ========================================================= */

function initializeAuthPage() {
    const authForm = document.getElementById("authForm");
    const authMode = document.getElementById("authMode");
    const authHeading = document.getElementById("authHeading");
    const nameField = document.getElementById("nameField");
    const nameInput = document.getElementById("name");
    const emailInput = document.getElementById("email");
    const passwordInput = document.getElementById("password");
    const authSubmit = document.getElementById("authSubmit");
    const showRegister = document.getElementById("showRegister");
    const showLogin = document.getElementById("showLogin");
    const authMessage = document.getElementById("authMessage");

    if (!authForm) return;

    const AUTH_API_URL = API_BASE_URL + "api";

    function displayMessage(message, isError = false) {
        authMessage.textContent = message;
        authMessage.classList.toggle("error", isError);
        authMessage.hidden = false;
    }

    function setAuthMode(mode) {

    const isRegister = mode === "register";

    authForm.reset();

    authMode.value = mode;

    nameField.hidden = !isRegister;
    nameInput.required = isRegister;

    authHeading.textContent = isRegister
        ? "Create your account"
        : "Welcome back";

    authSubmit.textContent = isRegister
        ? "Create Account"
        : "Login";

    showRegister.hidden = isRegister;
    showLogin.hidden = !isRegister;

    authMessage.hidden = true;
    authMessage.textContent = "";
}

    showRegister.addEventListener("click", function () {
        setAuthMode("register");
    });

    showLogin.addEventListener("click", function () {
        setAuthMode("login");
    });

    authForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        if (!authForm.reportValidity()) return;

        const mode = authMode.value;
        const email = emailInput.value.trim();
        const password = passwordInput.value;

        const requestData = {
            email: email,
            password: password
        };

        let endpoint = "/login";

        if (mode === "register") {
            requestData.name = nameInput.value.trim();
            endpoint = "/register";
        }

        authSubmit.disabled = true;
        authSubmit.textContent = "Please wait...";

        authMessage.hidden = true;

        try {
            const response = await fetch(
                AUTH_API_URL + endpoint,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(requestData)
                }
            );

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(
                    result.error || "Something went wrong."
                );
            }

            if (mode === "register") {
                displayMessage(
                    "Account created successfully! Please login."
                );

                setAuthMode("login");
                displayMessage(
                    "Account created successfully! Please login."
                );

                emailInput.value = email;
            } else {
                localStorage.setItem(
                    "civicsolve_access_token",
                    result.access_token
                );

                localStorage.setItem(
                    "civicsolve_user",
                    JSON.stringify(result.user)
                );

                displayMessage("Login successful! Redirecting...");

                setTimeout(function () {
                    window.location.href = "home.html";
                }, 1000);
            }

        } catch (error) {
            displayMessage(error.message, true);

        } finally {
            authSubmit.disabled = false;

            authSubmit.textContent =
                authMode.value === "register"
                    ? "Create Account"
                    : "Login";
        }
    });

    setAuthMode("login");
}




async function initializeProblemDetailsPage() {

    const problemDetails = document.getElementById("problemDetails");

    const params = new URLSearchParams(window.location.search);
    const problemId = params.get("id");

    if (!problemId || !/^\d+$/.test(problemId)) {
        problemDetails.textContent = "Invalid problem ID.";
        return;
    }

    try {

        const response = await fetch(
            `${API_BASE_URL}api/problems/${problemId}`
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.error || "Unable to load problem.");
        }

        const problem = result.problem;

        const imageHTML = problem.image_url
            ? `
                <div class="problem-detail-image">
                    <img
                        src="${escapeHTML(problem.image_url)}"
                        alt="${escapeHTML(problem.title)}"
                        style="width:100%; max-width:700px; height:auto; border-radius:12px; margin:20px 0;"
                        onerror="this.style.display='none';"
                    >
                </div>
            `
            : "";

        problemDetails.innerHTML = `
            <span class="category-badge">
                ${escapeHTML(problem.category)}
            </span>

            <h1>${escapeHTML(problem.title)}</h1>

            ${imageHTML}

            <p>${escapeHTML(problem.description)}</p>

            <p><strong>Location:</strong>
                ${escapeHTML(problem.location)}
            </p>

            <p><strong>Status:</strong>
                ${escapeHTML(problem.status)}
            </p>

            <p><strong>Reported by:</strong>
                ${escapeHTML(problem.reported_by)}
            </p>

            <p><strong>Date:</strong>
                ${escapeHTML(formatDate(problem.created_at))}
            </p>
        `;

        await loadProblemComments(problemId);
        await loadProblemSolutions(problemId);

        initializeCommentForm(problemId);
        initializeSolutionForm(problemId);

    } catch (error) {

        console.error("Problem details error:", error);

        problemDetails.textContent = error.message;
    }
}




async function loadProblemComments(problemId) {

    const commentsList = document.getElementById("commentsList");

    try {

        const response = await fetch(
            `${API_BASE_URL}api/problems/${problemId}/comments`
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.error || "Unable to load comments.");
        }

        if (result.comments.length === 0) {
            commentsList.textContent = "No comments yet. Be the first to comment!";
            return;
        }

        commentsList.innerHTML = result.comments.map(function (comment) {

            return `
                <div class="comment-item">
                    <strong>${escapeHTML(comment.name)}</strong>
                    <p>${escapeHTML(comment.comment_text)}</p>
                    <small>${escapeHTML(formatDate(comment.created_at))}</small>
                </div>
            `;

        }).join("");

    } catch (error) {

        console.error("Comments loading error:", error);

        commentsList.textContent = "Unable to load comments.";
    }
}



function initializeCommentForm(problemId) {

    const commentForm = document.getElementById("commentForm");
    const commentText = document.getElementById("commentText");

    commentForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const token = localStorage.getItem("civicsolve_access_token");

        if (!token) {
            alert("Please login to post a comment.");
            return;
        }

        const text = commentText.value.trim();

        if (!text) {
            alert("Please enter a comment.");
            return;
        }

        try {

            const response = await fetch(
                `${API_BASE_URL}api/problems/${problemId}/comments`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "Authorization": `Bearer ${token}`
                    },
                    body: JSON.stringify({
                        comment_text: text
                    })
                }
            );

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(result.error || "Unable to post comment.");
            }

            commentForm.reset();

            await loadProblemComments(problemId);

            alert("Comment posted successfully!");

        } catch (error) {

            console.error("Comment submission error:", error);
            alert(error.message);
        }
    });
}



async function loadProblemSolutions(problemId) {

    const solutionsList = document.getElementById("solutionsList");

    try {

        const response = await fetch(
            `${API_BASE_URL}api/problems/${problemId}/solutions`
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(result.error || "Unable to load solutions.");
        }

        if (result.solutions.length === 0) {
            solutionsList.textContent = "No solutions suggested yet. Share your idea!";
            return;
        }

        solutionsList.innerHTML = result.solutions.map(function (solution) {

            return `
                <div class="solution-item">
                    <strong>${escapeHTML(solution.name)}</strong>
                    <p>${escapeHTML(solution.solution_text)}</p>
                    <small>${escapeHTML(formatDate(solution.created_at))}</small>
                </div>
            `;

        }).join("");

    } catch (error) {

        console.error("Solutions loading error:", error);

        solutionsList.textContent = "Unable to load solutions.";
    }
}



function initializeSolutionForm(problemId) {

    const solutionForm = document.getElementById("solutionForm");
    const solutionText = document.getElementById("solutionText");

    solutionForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const token = localStorage.getItem("civicsolve_access_token");

        if (!token) {
            alert("Please login to suggest a solution.");
            return;
        }

        const text = solutionText.value.trim();

        if (!text) {
            alert("Please enter a solution.");
            return;
        }

        try {

            const response = await fetch(
                `${API_BASE_URL}api/problems/${problemId}/solutions`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "Authorization": `Bearer ${token}`
                    },
                    body: JSON.stringify({
                        solution_text: text
                    })
                }
            );

            const result = await response.json();

            if (!response.ok || !result.success) {
                throw new Error(result.error || "Unable to submit solution.");
            }

            solutionForm.reset();

            await loadProblemSolutions(problemId);

            alert("Solution submitted successfully!");

        } catch (error) {

            console.error("Solution submission error:", error);
            alert(error.message);
        }
    });
}
