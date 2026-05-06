// ==========================================
// PREMIUM THEME MANAGEMENT
// ==========================================

function applyThemeClasses(isLight, showToast = false) {
    // 1. Toggle body class
    document.body.classList.toggle('light-mode', isLight);

    // 2. Update icons in knobs
    document.querySelectorAll('#theme-icon, .theme-icon').forEach(icon => {
        icon.className = isLight ? 'fa-solid fa-sun' : 'fa-solid fa-moon';
    });

    // 3. Update labels
    document.querySelectorAll('#theme-label, .theme-label').forEach(label => {
        label.textContent = isLight ? 'LIGHT' : 'DARK';
    });

    // 4. Inject helper classes into dark-bg elements for light mode
    const darkBgs = document.querySelectorAll(
        '[class*="bg-[#0f172a]"], [class*="bg-[#1e293b]"], [class*="bg-slate-900"], [class*="bg-slate-800"]'
    );
    darkBgs.forEach(el => {
        if (isLight) el.classList.add('lt-deep');
        else el.classList.remove('lt-deep');
    });

    // 5. Lighten card inner elements
    const cardInners = document.querySelectorAll(
        '[class*="bg-white/5"], [class*="bg-white/10"], [class*="bg-white/20"]'
    );
    cardInners.forEach(el => {
        if (isLight) el.classList.add('lt-card-inner');
        else el.classList.remove('lt-card-inner');
    });

    // 6. Only show toast on manual user toggle
    if (showToast) showThemeToast(isLight);
}

function showThemeToast(isLight) {
    // Remove existing toast
    const old = document.getElementById('theme-toast');
    if (old) old.remove();

    const toast = document.createElement('div');
    toast.id = 'theme-toast';
    toast.innerHTML = isLight
        ? '<i class="fa-solid fa-sun mr-2 text-amber-400"></i><span>Light Mode activated</span>'
        : '<i class="fa-solid fa-moon mr-2 text-indigo-400"></i><span>Dark Mode activated</span>';
    toast.style.cssText = `
        position:fixed; bottom:90px; left:50%; transform:translateX(-50%) translateY(20px);
        background:${isLight ? 'rgba(255,255,255,0.95)' : 'rgba(15,23,42,0.95)'};
        color:${isLight ? '#0f172a' : '#f1f5f9'};
        padding:10px 20px; border-radius:999px; font-size:13px; font-weight:600;
        box-shadow:0 8px 32px rgba(0,0,0,0.25); display:flex; align-items:center;
        border:1px solid ${isLight ? 'rgba(15,23,42,0.12)' : 'rgba(255,255,255,0.1)'};
        z-index:9999; opacity:0;
        transition:all 0.3s cubic-bezier(0.34,1.56,0.64,1);
        backdrop-filter:blur(12px);
    `;
    document.body.appendChild(toast);
    requestAnimationFrame(() => {
        toast.style.opacity = '1';
        toast.style.transform = 'translateX(-50%) translateY(0)';
    });
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(-50%) translateY(10px)';
        setTimeout(() => toast.remove(), 350);
    }, 2200);
}

function toggleTheme() {
    const isLight = !document.body.classList.contains('light-mode');
    localStorage.setItem('theme', isLight ? 'light' : 'dark');
    applyThemeClasses(isLight, true); // show toast on manual toggle
}

function setThemePreference(theme) {
    const isLight = theme === 'light';
    if (document.body.classList.contains('light-mode') === isLight) return; // Already in preferred theme

    localStorage.setItem('theme', theme);
    applyThemeClasses(isLight, true); // show toast
}

function loadTheme() {
    const saved = localStorage.getItem('theme');
    const isLight = saved === 'light';
    applyThemeClasses(isLight, false); // no toast on page load
}

// Automatically load theme when DOM is ready
document.addEventListener('DOMContentLoaded', loadTheme);
