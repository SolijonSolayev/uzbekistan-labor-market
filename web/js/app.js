let allJobs = [];
let filteredJobs = [];
let reportData = {};
let currentPage = 1;
const rowsPerPage = 15;

document.addEventListener("DOMContentLoaded", () => {
    loadData();
    setupEventListeners();
});

async function loadData() {
    try {
        const reportResponse = await fetch("js/analysis_report.json");
        if (reportResponse.ok) {
            reportData = await reportResponse.json();
            updateStatsDOM();
        }
        const jobsResponse = await fetch("js/jobs_min.json");
        if (jobsResponse.ok) {
            allJobs = await jobsResponse.json();
            filteredJobs = [...allJobs];
            populateFilterOptions();
            renderJobsTable();
        } else {
            showError("Ma'lumotlar topilmadi. Avval Python skriptini ('python main.py') ishga tushiring.");
        }
    } catch (error) {
        console.error("Ma'lumot yuklashda xatolik:", error);
        showError("Ma'lumotlarni yuklashda xatolik yuz berdi. Iltimos, server/skript ishga tushirilganligini va index.html to'g'ri ochilganini tekshiring.");
    }
}

function updateStatsDOM() {
    if (!reportData || Object.keys(reportData).length === 0) return;
    document.getElementById("total-jobs-val").textContent = reportData.total_jobs || 0;
    const avgSalary = reportData.salary_stats ? reportData.salary_stats.avg : 0;
    if (avgSalary > 0) {
        const inMln = (avgSalary / 1000000).toFixed(1);
        document.getElementById("avg-salary-val").textContent = `${inMln} mln UZS`;
    } else {
        document.getElementById("avg-salary-val").textContent = "Noma'lum";
    }
    const locationsCount = reportData.locations ? reportData.locations.length : 0;
    document.getElementById("total-locations-val").textContent = locationsCount;
    const topSkill = reportData.top_skills && reportData.top_skills.length > 0 ? reportData.top_skills[0].skill : "Noma'lum";
    document.getElementById("top-skill-val").textContent = topSkill;
}

function populateFilterOptions() {
    const categories = new Set();
    const locations = new Set();
    allJobs.forEach(job => {
        if (job.category) categories.add(job.category);
        if (job.location) locations.add(job.location);
    });
    const categorySelect = document.getElementById("filter-category");
    categorySelect.innerHTML = '<option value="">Barchasi</option>';
    Array.from(categories).sort().forEach(cat => {
        categorySelect.innerHTML += `<option value="${cat}">${cat}</option>`;
    });
    const locationSelect = document.getElementById("filter-location");
    locationSelect.innerHTML = '<option value="">Barchasi</option>';
    Array.from(locations).sort().forEach(loc => {
        locationSelect.innerHTML += `<option value="${loc}">${loc}</option>`;
    });
}

function setupEventListeners() {
    document.getElementById("search-input").addEventListener("input", filterData);
    document.getElementById("filter-category").addEventListener("change", filterData);
    document.getElementById("filter-location").addEventListener("change", filterData);
    document.getElementById("filter-experience").addEventListener("change", filterData);
    document.getElementById("filter-salary").addEventListener("change", filterData);
    document.getElementById("filter-source").addEventListener("change", filterData);
    document.getElementById("btn-export-csv").addEventListener("click", exportToCSV);
    document.getElementById("btn-export-json").addEventListener("click", exportToJSON);
    document.getElementById("btn-prev").addEventListener("click", () => {
        if (currentPage > 1) {
            currentPage--;
            renderJobsTable();
        }
    });
    document.getElementById("btn-next").addEventListener("click", () => {
        const totalPages = Math.ceil(filteredJobs.length / rowsPerPage);
        if (currentPage < totalPages) {
            currentPage++;
            renderJobsTable();
        }
    });

    // Delegated click event to filter by clicked skill badge
    document.getElementById("jobs-tbody").addEventListener("click", (e) => {
        if (e.target && e.target.classList.contains("tag-skill")) {
            const skillName = e.target.textContent;
            document.getElementById("search-input").value = skillName;
            filterData();
        }
    });
}

function filterData() {
    const searchVal = document.getElementById("search-input").value.toLowerCase();
    const catVal = document.getElementById("filter-category").value;
    const locVal = document.getElementById("filter-location").value;
    const expVal = document.getElementById("filter-experience").value;
    const salaryVal = document.getElementById("filter-salary").value;
    const sourceVal = document.getElementById("filter-source").value;

    filteredJobs = allJobs.filter(job => {
        const matchesSearch = 
            job.title.toLowerCase().includes(searchVal) || 
            job.company.toLowerCase().includes(searchVal) ||
            (job.skills && job.skills.some(s => s.toLowerCase().includes(searchVal)));
        const matchesCategory = !catVal || job.category === catVal;
        const matchesLocation = !locVal || job.location === locVal;
        const matchesExperience = !expVal || job.experience_level === expVal;
        const matchesSource = !sourceVal || job.source === sourceVal;
        let matchesSalary = true;
        if (salaryVal === "has_salary") {
            matchesSalary = !!job.salary_avg;
        } else if (salaryVal === "high_salary") {
            matchesSalary = job.salary_avg && job.salary_avg >= 15000000;
        }
        return matchesSearch && matchesCategory && matchesLocation && matchesExperience && matchesSource && matchesSalary;
    });
    currentPage = 1;
    renderJobsTable();
}

function renderJobsTable() {
    const tbody = document.getElementById("jobs-tbody");
    tbody.innerHTML = "";
    if (filteredJobs.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="no-jobs-msg">
                    Qidiruv natijasida hech qanday vakansiya topilmadi.
                </td>
            </tr>
        `;
        document.getElementById("page-info").textContent = "Natija: 0 ta";
        document.getElementById("btn-prev").disabled = true;
        document.getElementById("btn-next").disabled = true;
        return;
    }
    const startIndex = (currentPage - 1) * rowsPerPage;
    const endIndex = Math.min(startIndex + rowsPerPage, filteredJobs.length);
    const paginatedItems = filteredJobs.slice(startIndex, endIndex);

    paginatedItems.forEach(job => {
        let salaryText = "Kelishiladi";
        if (job.salary_min && job.salary_max) {
            salaryText = `${(job.salary_min/1000000).toFixed(1)} - ${(job.salary_max/1000000).toFixed(1)} mln UZS`;
        } else if (job.salary_min) {
            salaryText = `Kamida ${(job.salary_min/1000000).toFixed(1)} mln UZS`;
        } else if (job.salary_max) {
            salaryText = `Maks. ${(job.salary_max/1000000).toFixed(1)} mln UZS`;
        }
        let skillsHtml = "";
        if (job.skills && job.skills.length > 0) {
            skillsHtml = `<div class="tag-list">${job.skills.map(s => `<span class="tag-skill" style="cursor: pointer;" title="Ushbu ko'nikma bo'yicha filterlash">${s}</span>`).join('')}</div>`;
        } else {
            skillsHtml = '<span style="color: var(--text-muted); font-size: 0.8rem;">Yo\'q</span>';
        }
        let sourceClass = "";
        if (job.source.toLowerCase().includes("olx")) sourceClass = "olx";
        else if (job.source.toLowerCase().includes("rabota")) sourceClass = "rabota";

        const row = `
            <tr>
                <td>
                    <a href="${job.url}" target="_blank" class="job-title">${escapeHTML(job.title)}</a>
                    <span style="font-size: 0.75rem; color: var(--text-muted); display: block; margin-top: 3px;">
                        ${job.experience_level || 'Middle'}
                    </span>
                </td>
                <td>${escapeHTML(job.company)}</td>
                <td>${escapeHTML(job.location)}</td>
                <td><span class="badge-source ${sourceClass}">${escapeHTML(job.source)}</span></td>
                <td style="font-weight: 500; color: #34d399;">${salaryText}</td>
                <td>${skillsHtml}</td>
            </tr>
        `;
        tbody.innerHTML += row;
    });

    const totalPages = Math.ceil(filteredJobs.length / rowsPerPage);
    document.getElementById("page-info").textContent = `Ko'rsatilmoqda ${startIndex + 1}-${endIndex} / Jami ${filteredJobs.length} ta e'lon`;
    document.getElementById("btn-prev").disabled = currentPage === 1;
    document.getElementById("btn-next").disabled = currentPage === totalPages;
}

function escapeHTML(str) {
    if (!str) return "";
    return str.replace(/[&<>'"]/g, 
        tag => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[tag] || tag)
    );
}

function showError(message) {
    const tbody = document.getElementById("jobs-tbody");
    if (tbody) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="no-jobs-msg" style="color: #ef4444; font-weight: 500;">
                    ⚠️ ${message}
                </td>
            </tr>
        `;
    }
}

function exportToCSV() {
    if (filteredJobs.length === 0) return;
    const headers = ["Sarlavha", "Kompaniya", "Shahar", "Manba", "Kategoriya", "Min Oylik", "Max Oylik", "Ko'nikmalar", "Tajriba Darajasi"];
    const rows = filteredJobs.map(job => [
        `"${job.title.replace(/"/g, '""')}"`,
        `"${job.company.replace(/"/g, '""')}"`,
        `"${job.location.replace(/"/g, '""')}"`,
        `"${job.source}"`,
        `"${job.category}"`,
        job.salary_min || "",
        job.salary_max || "",
        `"${(job.skills || []).join(', ')}"`,
        `"${job.experience_level || 'Middle'}"`
    ]);
    const csvContent = "\uFEFF" + [headers.join(","), ...rows.map(r => r.join(","))].join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", `ish_bozori_tahlili_${new Date().toISOString().slice(0,10)}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function exportToJSON() {
    if (filteredJobs.length === 0) return;
    const jsonString = JSON.stringify(filteredJobs, null, 2);
    const blob = new Blob([jsonString], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.setAttribute("href", url);
    link.setAttribute("download", `ish_bozori_tahlili_${new Date().toISOString().slice(0,10)}.json`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}
