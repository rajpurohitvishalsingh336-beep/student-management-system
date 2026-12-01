document.addEventListener('DOMContentLoaded', () => {
    // Sidebar toggle (desktop collapse + mobile drawer)
    const toggleBtn = document.getElementById('sidebarToggle');
    const backdrop = document.getElementById('sidebarBackdrop');

    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            if (window.innerWidth < 992) {
                document.body.classList.toggle('sms-sidebar-open');
            } else {
                document.body.classList.toggle('sms-sidebar-collapsed');
            }
        });
    }

    if (backdrop) {
        backdrop.addEventListener('click', () => {
            document.body.classList.remove('sms-sidebar-open');
        });
    }

    // Auto-dismiss alert banners after 5s
    document.querySelectorAll('.alert-dismissible.auto-dismiss').forEach((alertEl) => {
        setTimeout(() => {
            if (window.bootstrap && bootstrap.Alert) {
                bootstrap.Alert.getOrCreateInstance(alertEl).close();
            }
        }, 5000);
    });

    // Bulk attendance quick-select buttons
    document.querySelectorAll('[data-mark-all]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const targetStatus = btn.getAttribute('data-mark-all');
            document.querySelectorAll(`input[type="radio"][value="${targetStatus}"]`).forEach((radio) => {
                radio.checked = true;
            });
        });
    });

    // Live percentage & grade preview for ExamMark form
    const obtainedInput = document.getElementById('id_marks_obtained');
    const maxInput = document.getElementById('id_max_marks');
    const pctPreview = document.getElementById('livePercentagePreview');
    const gradePreview = document.getElementById('liveGradePreview');

    function computeGrade(pct) {
        if (pct >= 90) return 'A+';
        if (pct >= 80) return 'A';
        if (pct >= 70) return 'B+';
        if (pct >= 60) return 'B';
        if (pct >= 50) return 'C';
        if (pct >= 40) return 'D';
        return 'F';
    }

    function updateMarkPreview() {
        if (!obtainedInput || !maxInput || !pctPreview || !gradePreview) return;
        const obtained = parseFloat(obtainedInput.value);
        const maxMarks = parseFloat(maxInput.value);
        if (Number.isFinite(obtained) && Number.isFinite(maxMarks) && maxMarks > 0 && obtained >= 0) {
            const pct = Math.min(100, (obtained / maxMarks) * 100);
            pctPreview.textContent = `${pct.toFixed(2)}%`;
            gradePreview.textContent = computeGrade(pct);
        } else {
            pctPreview.textContent = '--%';
            gradePreview.textContent = '--';
        }
    }

    if (obtainedInput && maxInput) {
        obtainedInput.addEventListener('input', updateMarkPreview);
        maxInput.addEventListener('input', updateMarkPreview);
        updateMarkPreview();
    }
});
