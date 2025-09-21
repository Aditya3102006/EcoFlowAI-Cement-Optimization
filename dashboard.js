// Premium AI Cement Plant Optimizer - Dashboard JavaScript

// Global variables
let energyChart, statusChart;
let isDataUpdating = false;

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeCharts();
    startRealTimeUpdates();
    setupEventListeners();
});

// Initialize all charts
function initializeCharts() {
    initializeEnergyChart();
    initializeStatusChart();
}

// Initialize energy consumption chart
function initializeEnergyChart() {
    const ctx = document.getElementById('energyChart').getContext('2d');
    energyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Energy Usage (kWh)',
                data: [],
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4,
                fill: true,
                pointBackgroundColor: '#667eea',
                pointBorderColor: '#667eea',
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: 'white',
                    bodyColor: 'white',
                    borderColor: '#667eea',
                    borderWidth: 1
                }
            },
            scales: {
                x: {
                    display: true,
                    grid: {
                        display: false
                    },
                    ticks: {
                        color: '#6c757d',
                        font: {
                            size: 12
                        }
                    }
                },
                y: {
                    display: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.1)',
                        drawBorder: false
                    },
                    ticks: {
                        color: '#6c757d',
                        font: {
                            size: 12
                        }
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            }
        }
    });
}

// Initialize system status chart
function initializeStatusChart() {
    const ctx = document.getElementById('statusChart').getContext('2d');
    statusChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Operational', 'Maintenance', 'Alert'],
            datasets: [{
                data: [85, 10, 5],
                backgroundColor: [
                    '#28a745',
                    '#ffc107',
                    '#dc3545'
                ],
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true,
                        font: {
                            size: 12
                        }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: 'white',
                    bodyColor: 'white',
                    borderColor: '#667eea',
                    borderWidth: 1
                }
            },
            cutout: '60%'
        }
    });
}

// Start real-time data updates
function startRealTimeUpdates() {
    // Initial data load
    updateDashboardData();
    
    // Update every 2 seconds
    setInterval(updateDashboardData, 2000);
}

// Update dashboard data
async function updateDashboardData() {
    if (isDataUpdating) return;
    
    isDataUpdating = true;
    
    try {
        // Fetch sensor data
        const sensorResponse = await fetch('/api/sensor-data');
        const sensorData = await sensorResponse.json();
        
        // Fetch KPIs
        const kpiResponse = await fetch('/api/kpis');
        const kpiData = await kpiResponse.json();
        
        // Update UI with new data
        updateKPIs(kpiData);
        updateEnergyChart(sensorData.data);
        updateSensorGrid(sensorData.data);
        updateStatusChart();
        
    } catch (error) {
        console.error('Error updating dashboard data:', error);
        showNotification('Error updating data. Please refresh the page.', 'error');
    } finally {
        isDataUpdating = false;
    }
}

// Update KPI values
function updateKPIs(data) {
    const kpiElements = {
        'energyEfficiency': data.energy_efficiency + '%',
        'plantUptime': data.uptime + '%',
        'maintenanceScore': data.maintenance_score,
        'costSavings': '$' + (data.cost_savings / 1000).toFixed(1) + 'K'
    };
    
    Object.entries(kpiElements).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    });
}

// Update energy chart with new data
function updateEnergyChart(sensorData) {
    const now = new Date();
    const timeLabel = now.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
    
    // Add new data point
    energyChart.data.labels.push(timeLabel);
    energyChart.data.datasets[0].data.push(sensorData.energy_usage);
    
    // Keep only last 20 data points
    if (energyChart.data.labels.length > 20) {
        energyChart.data.labels.shift();
        energyChart.data.datasets[0].data.shift();
    }
    
    // Update chart
    energyChart.update('none');
}

// Update sensor grid
function updateSensorGrid(data) {
    const sensors = [
        { key: 'temperature', label: 'Temperature', icon: 'fas fa-thermometer-half', unit: '°C', color: '#dc3545' },
        { key: 'pressure', label: 'Pressure', icon: 'fas fa-tachometer-alt', unit: 'bar', color: '#007bff' },
        { key: 'energy_usage', label: 'Energy', icon: 'fas fa-bolt', unit: 'kWh', color: '#ffc107' },
        { key: 'kiln_speed', label: 'Kiln Speed', icon: 'fas fa-cog', unit: 'rpm', color: '#28a745' },
        { key: 'material_flow', label: 'Material Flow', icon: 'fas fa-stream', unit: 't/h', color: '#6f42c1' },
        { key: 'vibration', label: 'Vibration', icon: 'fas fa-vibration', unit: 'mm/s', color: '#fd7e14' },
        { key: 'humidity', label: 'Humidity', icon: 'fas fa-tint', unit: '%', color: '#20c997' },
        { key: 'co2_emissions', label: 'CO2 Emissions', icon: 'fas fa-smog', unit: 'kg/h', color: '#6c757d' }
    ];
    
    const sensorGrid = document.getElementById('sensorGrid');
    if (sensorGrid) {
        sensorGrid.innerHTML = sensors.map(sensor => `
            <div class="sensor-card">
                <div class="sensor-icon" style="background: ${sensor.color};">
                    <i class="${sensor.icon}"></i>
                </div>
                <div class="sensor-value">${data[sensor.key].toFixed(1)}</div>
                <div class="sensor-label">${sensor.label} (${sensor.unit})</div>
            </div>
        `).join('');
    }
}

// Update status chart
function updateStatusChart() {
    // Simulate status changes
    const operational = 80 + Math.random() * 15;
    const maintenance = 5 + Math.random() * 10;
    const alert = 100 - operational - maintenance;
    
    statusChart.data.datasets[0].data = [
        Math.round(operational),
        Math.round(maintenance),
        Math.round(alert)
    ];
    
    statusChart.update('none');
}

// Setup event listeners
function setupEventListeners() {
    // Chart time period buttons
    const timeButtons = document.querySelectorAll('.btn-group .btn');
    timeButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Remove active class from all buttons
            timeButtons.forEach(btn => btn.classList.remove('active'));
            // Add active class to clicked button
            this.classList.add('active');
            
            // Update chart based on selected period
            updateChartPeriod(this.textContent.trim());
        });
    });
    
    // Sidebar toggle
    const sidebarToggle = document.getElementById('sidebarToggle');
    if (sidebarToggle) {
        sidebarToggle.addEventListener('click', function() {
            const sidebar = document.getElementById('sidebar');
            const mainContent = document.getElementById('mainContent');
            
            sidebar.classList.toggle('collapsed');
            mainContent.classList.toggle('expanded');
        });
    }
    
    // Responsive sidebar for mobile
    if (window.innerWidth <= 768) {
        const sidebar = document.getElementById('sidebar');
        const mainContent = document.getElementById('mainContent');
        
        sidebar.classList.add('collapsed');
        mainContent.classList.add('expanded');
    }
}

// Update chart based on selected time period
function updateChartPeriod(period) {
    // This would typically fetch different data based on the period
    console.log('Updating chart for period:', period);
    
    // For demo purposes, we'll just show a notification
    showNotification(`Chart updated for ${period} view`, 'info');
}

// Show notification
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Auto remove after 3 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 3000);
}

// Utility function to format numbers
function formatNumber(num, decimals = 1) {
    return parseFloat(num).toFixed(decimals);
}

// Utility function to format currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}

// Handle window resize
window.addEventListener('resize', function() {
    // Update charts on resize
    if (energyChart) energyChart.resize();
    if (statusChart) statusChart.resize();
    
    // Handle mobile sidebar
    if (window.innerWidth <= 768) {
        const sidebar = document.getElementById('sidebar');
        const mainContent = document.getElementById('mainContent');
        
        if (sidebar && mainContent) {
            sidebar.classList.add('collapsed');
            mainContent.classList.add('expanded');
        }
    }
});

// Export functions for global access
window.updateDashboardData = updateDashboardData;
window.showNotification = showNotification;
