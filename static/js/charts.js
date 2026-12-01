function readJsonData(elementId) {
    const el = document.getElementById(elementId);
    if (!el) return null;
    try {
        return JSON.parse(el.textContent);
    } catch {
        return null;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    if (typeof Chart === 'undefined') return;

    Chart.defaults.font.family = "'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif";
    Chart.defaults.color = '#64748b';

    // Dashboard charts
    const dashData = readJsonData('dashboard-chart-data');
    if (dashData) {
        const attCtx = document.getElementById('dashboardAttendanceChart');
        if (attCtx && dashData.attendance_trend) {
            new Chart(attCtx, {
                type: 'bar',
                data: {
                    labels: dashData.attendance_trend.labels,
                    datasets: [
                        {
                            label: 'Present',
                            data: dashData.attendance_trend.present,
                            backgroundColor: '#22c55e',
                            borderRadius: 6,
                        },
                        {
                            label: 'Late',
                            data: dashData.attendance_trend.late,
                            backgroundColor: '#f59e0b',
                            borderRadius: 6,
                        },
                        {
                            label: 'Absent',
                            data: dashData.attendance_trend.absent,
                            backgroundColor: '#ef4444',
                            borderRadius: 6,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: { grid: { display: false } },
                        y: { beginAtZero: true, ticks: { precision: 0 } },
                    },
                    plugins: {
                        legend: { position: 'top' },
                    },
                },
            });
        }

        const genderCtx = document.getElementById('dashboardGenderChart');
        if (genderCtx && dashData.gender_breakdown) {
            new Chart(genderCtx, {
                type: 'doughnut',
                data: {
                    labels: dashData.gender_breakdown.labels,
                    datasets: [
                        {
                            data: dashData.gender_breakdown.counts,
                            backgroundColor: ['#4f46e5', '#ec4899', '#06b6d4'],
                            borderWidth: 2,
                            borderColor: '#ffffff',
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '66%',
                    plugins: {
                        legend: { position: 'bottom' },
                    },
                },
            });
        }

        const deptCtx = document.getElementById('dashboardDepartmentChart');
        if (deptCtx && dashData.department_stats) {
            new Chart(deptCtx, {
                type: 'bar',
                data: {
                    labels: dashData.department_stats.labels,
                    datasets: [
                        {
                            label: 'Students',
                            data: dashData.department_stats.counts,
                            backgroundColor: 'rgba(79, 70, 229, 0.85)',
                            borderRadius: 6,
                            yAxisID: 'y',
                        },
                        {
                            label: 'Avg Marks %',
                            data: dashData.department_stats.avg_marks,
                            type: 'line',
                            borderColor: '#0ea5e9',
                            backgroundColor: '#0ea5e9',
                            tension: 0.3,
                            yAxisID: 'y1',
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: { grid: { display: false } },
                        y: { beginAtZero: true, ticks: { precision: 0 }, position: 'left' },
                        y1: { beginAtZero: true, max: 100, position: 'right', grid: { drawOnChartArea: false } },
                    },
                },
            });
        }

        const gradeCtx = document.getElementById('dashboardGradeChart');
        if (gradeCtx && dashData.grade_distribution) {
            new Chart(gradeCtx, {
                type: 'bar',
                data: {
                    labels: dashData.grade_distribution.labels,
                    datasets: [
                        {
                            label: 'Exam Records',
                            data: dashData.grade_distribution.counts,
                            backgroundColor: ['#16a34a', '#22c55e', '#3b82f6', '#6366f1', '#f59e0b', '#fb923c', '#ef4444'],
                            borderRadius: 6,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { grid: { display: false } },
                        y: { beginAtZero: true, ticks: { precision: 0 } },
                    },
                },
            });
        }
    }

    // Attendance analytics page charts
    const attData = readJsonData('attendance-chart-data');
    if (attData) {
        const trendCtx = document.getElementById('attendanceTrendChart');
        if (trendCtx && attData.trend) {
            new Chart(trendCtx, {
                type: 'line',
                data: {
                    labels: attData.trend.labels,
                    datasets: [
                        {
                            label: 'Present',
                            data: attData.trend.present,
                            borderColor: '#22c55e',
                            backgroundColor: 'rgba(34, 197, 94, 0.14)',
                            fill: true,
                            tension: 0.35,
                        },
                        {
                            label: 'Absent',
                            data: attData.trend.absent,
                            borderColor: '#ef4444',
                            backgroundColor: 'rgba(239, 68, 68, 0.1)',
                            fill: true,
                            tension: 0.35,
                        },
                        {
                            label: 'Late',
                            data: attData.trend.late,
                            borderColor: '#f59e0b',
                            tension: 0.35,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
                },
            });
        }

        const statusCtx = document.getElementById('attendanceStatusChart');
        if (statusCtx && attData.status_breakdown) {
            new Chart(statusCtx, {
                type: 'doughnut',
                data: {
                    labels: attData.status_breakdown.labels,
                    datasets: [
                        {
                            data: attData.status_breakdown.counts,
                            backgroundColor: ['#22c55e', '#ef4444', '#f59e0b'],
                            borderWidth: 2,
                            borderColor: '#fff',
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '65%',
                    plugins: { legend: { position: 'bottom' } },
                },
            });
        }

        const deptRateCtx = document.getElementById('attendanceDeptChart');
        if (deptRateCtx && attData.department_rates) {
            new Chart(deptRateCtx, {
                type: 'bar',
                data: {
                    labels: attData.department_rates.labels,
                    datasets: [
                        {
                            label: 'Attendance %',
                            data: attData.department_rates.rates,
                            backgroundColor: '#4f46e5',
                            borderRadius: 6,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: { y: { beginAtZero: true, max: 100 } },
                },
            });
        }
    }

    // Marks page charts
    const marksData = readJsonData('marks-chart-data');
    if (marksData) {
        const gradeCtx = document.getElementById('marksGradeChart');
        if (gradeCtx && marksData.grades) {
            new Chart(gradeCtx, {
                type: 'bar',
                data: {
                    labels: marksData.grades.labels,
                    datasets: [
                        {
                            label: 'Students',
                            data: marksData.grades.counts,
                            backgroundColor: '#4f46e5',
                            borderRadius: 6,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
                },
            });
        }

        const subjCtx = document.getElementById('marksSubjectChart');
        if (subjCtx && marksData.subjects) {
            new Chart(subjCtx, {
                type: 'bar',
                data: {
                    labels: marksData.subjects.labels,
                    datasets: [
                        {
                            label: 'Average %',
                            data: marksData.subjects.averages,
                            backgroundColor: '#0ea5e9',
                            borderRadius: 6,
                        },
                    ],
                },
                options: {
                    indexAxis: 'y',
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: { x: { beginAtZero: true, max: 100 } },
                },
            });
        }
    }

    // Student Profile page charts
    const profileData = readJsonData('profile-chart-data');
    if (profileData) {
        const pAttCtx = document.getElementById('profileAttendanceChart');
        if (pAttCtx && profileData.attendance) {
            new Chart(pAttCtx, {
                type: 'doughnut',
                data: {
                    labels: profileData.attendance.labels,
                    datasets: [
                        {
                            data: profileData.attendance.counts,
                            backgroundColor: ['#22c55e', '#ef4444', '#f59e0b'],
                            borderWidth: 2,
                            borderColor: '#fff',
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '64%',
                    plugins: { legend: { position: 'bottom' } },
                },
            });
        }

        const pMarksCtx = document.getElementById('profileMarksChart');
        if (pMarksCtx && profileData.marks) {
            new Chart(pMarksCtx, {
                type: 'bar',
                data: {
                    labels: profileData.marks.labels,
                    datasets: [
                        {
                            label: 'Score %',
                            data: profileData.marks.percentages,
                            backgroundColor: '#4f46e5',
                            borderRadius: 6,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: { y: { beginAtZero: true, max: 100 } },
                },
            });
        }
    }
});
