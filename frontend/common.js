const API_BASE = "http://127.0.0.1:8000";

// ---------------- i18n ----------------

const translations = {
    en: {
        history_btn: "History",
        logout_btn: "Log Out",
        history_empty: "No past cases yet.",
        history_load_error: "Couldn't load history.",
        history_open_error: "Couldn't load that case. It may have been removed.",

        login_subtitle: "Sign in to access your case history",
        tab_login: "Log In",
        tab_signup: "Sign Up",
        label_identifier: "Email or Phone Number",
        placeholder_identifier: "you@example.com or 9876543210",
        label_password: "Password",
        placeholder_login_password: "Enter your password",
        btn_login: "Log In",
        btn_logging_in: "Logging in...",
        label_email: "Email",
        placeholder_email: "you@example.com",
        label_phone: "Phone Number",
        placeholder_phone: "9876543210",
        placeholder_signup_password: "At least 6 characters",
        hint_password: "Used to secure your account and case history.",
        btn_signup: "Create Account",
        btn_creating: "Creating account...",
        login_footer_note: "Your case history is private to your account and stored only on this app's server.",

        home_tagline: "AI-Powered Legal Assistant",
        home_sub: "Describe your legal situation and get a clear, structured breakdown of the laws that apply to it.",
        btn_get_started: "Get Started",

        write_lead_1: "Write your ",
        write_lead_2: "case scenario",
        write_lead_3: " to get the relevant information about its laws",
        write_lead_html: "Write your <span>case scenario</span> to get the relevant information about its laws",
        write_sub: "Be as specific as you can — what happened, who was involved, and when — so the analysis is grounded in the right sections of law.",
        write_placeholder: "e.g. My landlord is refusing to return my security deposit two months after I vacated the flat, even though there was no damage and I gave proper notice...",
        btn_analyze: "Analyze",
        error_empty_case: "Please describe your situation first.",
        error_no_file: "Please choose a file first.",
        overlay_text: "Analyzing your case...",
        overlay_text_document: "Reading and analyzing your document...",
        overlay_sub: "This can take a little while. Please don't close this tab.",
        error_backend: "Couldn't reach the backend. Make sure the server is running, then try again.",

        mode_write: "Write Case",
        mode_upload: "Upload Document",
        dropzone_text: "Click to choose a file, or drag and drop it here",
        dropzone_hint: "Supports PDF, DOCX, TXT, JPG, PNG — including scanned documents with no selectable text",
        remove_file: "Remove",
        provider_label: "AI Engine",
        provider_note_gemini: "Uses Google's Gemini model in the cloud. Requires a Gemini API key configured on the server. Best for reading scanned or image-only documents.",

        label_case_type: "Case Type",
        label_sections: "Relevant Sections & IPCs",
        label_next_steps: "Next Steps To Follow",
        label_suggestions: "Suggestions",
        default_disclaimer: "This is AI-generated information for educational purposes only, and is not a substitute for advice from a qualified lawyer.",
        btn_analyze_another: "Analyze Another Case",
        btn_back_home: "Back to Home",
        empty_title: "No analysis found",
        empty_sub: "It looks like you reached this page directly. Start by describing your case.",
        btn_describe_case: "Describe Your Case",
    },
    hi: {
        history_btn: "इतिहास",
        logout_btn: "लॉग आउट",
        history_empty: "अभी तक कोई पुराना मामला नहीं है।",
        history_load_error: "इतिहास लोड नहीं हो सका।",
        history_open_error: "वह मामला लोड नहीं हो सका। हो सकता है इसे हटा दिया गया हो।",

        login_subtitle: "अपने मामलों का इतिहास देखने के लिए साइन इन करें",
        tab_login: "लॉग इन",
        tab_signup: "साइन अप",
        label_identifier: "ईमेल या फ़ोन नंबर",
        placeholder_identifier: "you@example.com या 9876543210",
        label_password: "पासवर्ड",
        placeholder_login_password: "अपना पासवर्ड डालें",
        btn_login: "लॉग इन करें",
        btn_logging_in: "लॉग इन हो रहा है...",
        label_email: "ईमेल",
        placeholder_email: "you@example.com",
        label_phone: "फ़ोन नंबर",
        placeholder_phone: "9876543210",
        placeholder_signup_password: "कम से कम 6 अक्षर",
        hint_password: "आपके खाते और मामलों के इतिहास को सुरक्षित रखने के लिए उपयोग किया जाता है।",
        btn_signup: "खाता बनाएँ",
        btn_creating: "खाता बनाया जा रहा है...",
        login_footer_note: "आपके मामलों का इतिहास केवल आपके खाते के लिए निजी है और केवल इस ऐप के सर्वर पर संग्रहीत है।",

        home_tagline: "AI-संचालित कानूनी सहायक",
        home_sub: "अपनी कानूनी स्थिति बताएं और उस पर लागू होने वाले कानूनों का स्पष्ट, संरचित विवरण पाएं।",
        btn_get_started: "शुरू करें",

        write_lead_1: "अपने ",
        write_lead_2: "मामले का विवरण",
        write_lead_3: " लिखें ताकि उससे जुड़े कानूनों की जानकारी मिल सके",
        write_lead_html: "अपने <span>मामले का विवरण</span> लिखें ताकि उससे जुड़े कानूनों की जानकारी मिल सके",
        write_sub: "जितना हो सके उतना विशिष्ट रहें — क्या हुआ, कौन शामिल था, और कब — ताकि विश्लेषण सही कानूनी धाराओं पर आधारित हो।",
        write_placeholder: "उदाहरण: मेरा मकान मालिक फ्लैट खाली करने के दो महीने बाद भी मेरी सिक्योरिटी डिपॉज़िट लौटाने से मना कर रहा है, जबकि कोई नुकसान नहीं हुआ था और मैंने उचित नोटिस दिया था...",
        btn_analyze: "विश्लेषण करें",
        error_empty_case: "कृपया पहले अपनी स्थिति बताएं।",
        error_no_file: "कृपया पहले एक फ़ाइल चुनें।",
        overlay_text: "आपके मामले का विश्लेषण किया जा रहा है...",
        overlay_text_document: "आपका दस्तावेज़ पढ़ा और विश्लेषित किया जा रहा है...",
        overlay_sub: "इसमें थोड़ा समय लग सकता है। कृपया इस टैब को बंद न करें।",
        error_backend: "बैकएंड से संपर्क नहीं हो सका। सुनिश्चित करें कि सर्वर चल रहा है, फिर दोबारा कोशिश करें।",

        mode_write: "मामला लिखें",
        mode_upload: "दस्तावेज़ अपलोड करें",
        dropzone_text: "फ़ाइल चुनने के लिए क्लिक करें, या इसे यहाँ खींच कर छोड़ें",
        dropzone_hint: "PDF, DOCX, TXT, JPG, PNG समर्थित हैं — बिना टेक्स्ट वाले स्कैन किए गए दस्तावेज़ों सहित",
        remove_file: "हटाएं",
        provider_label: "AI इंजन",
        provider_note_gemini: "क्लाउड में Google के Gemini मॉडल का उपयोग करता है। सर्वर पर Gemini API कुंजी कॉन्फ़िगर होनी चाहिए। स्कैन किए गए या इमेज-ओनली दस्तावेज़ों को पढ़ने के लिए सबसे अच्छा।",

        label_case_type: "मामले का प्रकार",
        label_sections: "संबंधित धाराएँ और IPC",
        label_next_steps: "आगे उठाए जाने वाले कदम",
        label_suggestions: "सुझाव",
        default_disclaimer: "यह AI-जनित जानकारी केवल शैक्षिक उद्देश्यों के लिए है, और यह किसी योग्य वकील की सलाह का विकल्प नहीं है।",
        btn_analyze_another: "एक और मामला विश्लेषित करें",
        btn_back_home: "होम पर वापस जाएँ",
        empty_title: "कोई विश्लेषण नहीं मिला",
        empty_sub: "लगता है आप सीधे इस पृष्ठ पर पहुँच गए हैं। अपने मामले का विवरण देकर शुरू करें।",
        btn_describe_case: "अपना मामला बताएं",
    },
};

function getLang() {
    return localStorage.getItem("legalSathiLang") || "en";
}

function setLang(lang) {
    localStorage.setItem("legalSathiLang", lang);
}

function t(key) {
    const lang = getLang();
    return (translations[lang] && translations[lang][key]) || translations.en[key] || key;
}

// Applies translations to any element with data-i18n / data-i18n-placeholder
// attributes on the current page. Call after the page's static markup exists.
function applyTranslations() {
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
        el.textContent = t(el.getAttribute("data-i18n"));
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
        el.placeholder = t(el.getAttribute("data-i18n-placeholder"));
    });
    document.documentElement.setAttribute("lang", getLang());
}

// For elements whose translated text includes inline markup (e.g. a <span>
// around one word), use data-i18n-html="key" with a "<key>_html" translation.
function applyHtmlTranslations() {
    document.querySelectorAll("[data-i18n-html]").forEach(function (el) {
        el.innerHTML = t(el.getAttribute("data-i18n-html") + "_html");
    });
}

// ---------------- Auth / session ----------------

function getToken() {
    return localStorage.getItem("legalSathiToken");
}

function getUserEmail() {
    return localStorage.getItem("legalSathiEmail") || "";
}

function saveSession(token, email, phone) {
    localStorage.setItem("legalSathiToken", token);
    localStorage.setItem("legalSathiEmail", email || "");
    localStorage.setItem("legalSathiPhone", phone || "");
}

function clearSession() {
    localStorage.removeItem("legalSathiToken");
    localStorage.removeItem("legalSathiEmail");
    localStorage.removeItem("legalSathiPhone");
}

function requireAuth() {
    if (!getToken()) {
        window.location.href = "login.html";
        return false;
    }
    return true;
}

async function authFetch(path, options) {
    options = options || {};
    options.headers = Object.assign({}, options.headers, {
        "Authorization": "Bearer " + getToken()
    });
    const res = await fetch(API_BASE + path, options);

    if (res.status === 401) {
        clearSession();
        window.location.href = "login.html";
        throw new Error("Session expired. Please log in again.");
    }

    return res;
}

async function logout() {
    try {
        await authFetch("/logout", { method: "POST" });
    } catch (e) {
        // Ignore — we're logging out either way.
    }
    clearSession();
    window.location.href = "login.html";
}

// ---------------- Shared top bar ----------------

async function renderTopBar(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    const currentLang = getLang();

    container.innerHTML = `
        <a href="index.html" class="ls-topbar-brand">LEGAL SATHI</a>
        <div class="ls-topbar-right">
            <div class="ls-lang-toggle" id="lsLangToggle">
                <button class="ls-lang-btn ${currentLang === 'en' ? 'active' : ''}" data-lang="en">EN</button>
                <button class="ls-lang-btn ${currentLang === 'hi' ? 'active' : ''}" data-lang="hi">हिं</button>
            </div>
            <div class="ls-history-wrap">
                <button class="ls-history-btn" id="lsHistoryBtn" data-i18n="history_btn">History</button>
                <div class="ls-history-dropdown" id="lsHistoryDropdown">
                    <div class="ls-history-empty">Loading...</div>
                </div>
            </div>
            <span class="ls-user-email">${escapeHtml(getUserEmail())}</span>
            <button class="ls-logout-btn" id="lsLogoutBtn" data-i18n="logout_btn">Log Out</button>
        </div>
    `;

    document.getElementById("lsLogoutBtn").addEventListener("click", logout);

    document.querySelectorAll("#lsLangToggle .ls-lang-btn").forEach(function (btn) {
        btn.addEventListener("click", function () {
            setLang(btn.getAttribute("data-lang"));
            location.reload();
        });
    });

    const historyBtn = document.getElementById("lsHistoryBtn");
    const dropdown = document.getElementById("lsHistoryDropdown");

    historyBtn.addEventListener("click", function (e) {
        e.stopPropagation();
        dropdown.classList.toggle("open");
    });

    document.addEventListener("click", function () {
        dropdown.classList.remove("open");
    });

    dropdown.addEventListener("click", function (e) {
        e.stopPropagation();
    });

    applyTranslations();
    loadHistoryIntoDropdown();
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str || "";
    return div.innerHTML;
}

async function loadHistoryIntoDropdown() {
    const dropdown = document.getElementById("lsHistoryDropdown");
    if (!dropdown) return;

    try {
        const res = await authFetch("/history");
        const data = await res.json();
        const items = data.history || [];

        if (!items.length) {
            dropdown.innerHTML = `<div class="ls-history-empty">${t("history_empty")}</div>`;
            return;
        }

        dropdown.innerHTML = items.map(function (item) {
            const preview = escapeHtml((item.case_text || "").slice(0, 70)) +
                ((item.case_text || "").length > 70 ? "..." : "");
            const type = escapeHtml(item.case_type || "Case");
            const date = new Date(item.created_at + "Z").toLocaleString();
            return `
                <div class="ls-history-item" data-id="${item.id}">
                    <div class="ls-history-item-type">${type}</div>
                    <div class="ls-history-item-preview">${preview}</div>
                    <div class="ls-history-item-date">${date}</div>
                </div>
            `;
        }).join("");

        dropdown.querySelectorAll(".ls-history-item").forEach(function (el) {
            el.addEventListener("click", function () {
                openHistoryItem(el.getAttribute("data-id"));
            });
        });

    } catch (err) {
        dropdown.innerHTML = `<div class="ls-history-empty">${t("history_load_error")}</div>`;
    }
}

async function openHistoryItem(id) {
    try {
        const res = await authFetch("/history/" + id);
        if (!res.ok) throw new Error("Not found");
        const data = await res.json();

        sessionStorage.setItem("legalSathiCaseText", data.case_text || "");
        sessionStorage.setItem("legalSathiResult", JSON.stringify(data.result));
        window.location.href = "results.html";

    } catch (err) {
        alert(t("history_open_error"));
    }
}
