/**
 * SRM DRIVESYNC - INTERACTIVE JAVASCRIPT CONTROLLER
 * Real-time quotes, dynamic calculations, chart rendering, and UX enhancements.
 */

document.addEventListener('DOMContentLoaded', () => {
    initBookingCalculator();
    initReturnSettlementCalculator();
    initDashboardCharts();
});

/**
 * 1. LIVE BOOKING QUOTE CALCULATOR
 * Listens to date pickers & coupons, calls /api/quote, and updates DOM in real time.
 */
function initBookingCalculator() {
    const pickupInput = document.getElementById('pickup_date');
    const returnInput = document.getElementById('return_date');
    const couponInput = document.getElementById('coupon_code');
    const categoryIdInput = document.getElementById('category_id');

    if (!pickupInput || !returnInput || !categoryIdInput) return;

    function recalculateQuote() {
        const catId = categoryIdInput.value;
        const pickupVal = pickupInput.value;
        const returnVal = returnInput.value;
        const couponVal = couponInput ? couponInput.value.trim().toUpperCase() : '';

        if (!pickupVal || !returnVal) return;

        let discount = 0;
        if (couponVal === 'SRMSTUDENT10') discount = 10;
        else if (couponVal === 'SRMEV15') discount = 15;
        else if (couponVal === 'WEEKEND5') discount = 5;

        fetch('/api/quote', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                category_id: catId,
                pickup_date: pickupVal,
                return_date: returnVal,
                discount_percent: discount
            })
        })
        .then(res => res.json())
        .then(data => {
            if (data.status === 'success') {
                const q = data.quote;
                updateElement('quote_duration', `${q.rental_duration_days} Day(s)`);
                updateElement('quote_base_fee', `₹${q.base_rental_fee.toFixed(2)}`);
                updateElement('quote_discount', `-₹${q.discount_amount.toFixed(2)} (${q.discount_percent}%)`);
                updateElement('quote_tax', `₹${q.tax_amount.toFixed(2)} (18% GST)`);
                updateElement('quote_deposit', `₹${q.deposit_amount.toFixed(2)}`);
                updateElement('quote_total', `₹${q.total_estimated_amount.toFixed(2)}`);

                const warningBox = document.getElementById('date_error_msg');
                if (warningBox) warningBox.style.display = 'none';

                const submitBtn = document.getElementById('confirm_booking_btn');
                if (submitBtn) submitBtn.disabled = false;
            } else {
                showBookingDateError(data.message);
            }
        })
        .catch(err => {
            console.error("Quote fetch failed", err);
        });
    }

    function showBookingDateError(msg) {
        const warningBox = document.getElementById('date_error_msg');
        if (warningBox) {
            warningBox.innerText = msg;
            warningBox.style.display = 'block';
        }
        const submitBtn = document.getElementById('confirm_booking_btn');
        if (submitBtn) submitBtn.disabled = true;
    }

    pickupInput.addEventListener('change', recalculateQuote);
    returnInput.addEventListener('change', recalculateQuote);
    if (couponInput) couponInput.addEventListener('input', recalculateQuote);
}

/**
 * 2. STAFF RETURN INSPECTION & SETTLEMENT CALCULATOR
 * Real-time math for odometer differences, fuel deficit penalties, and deposit refunds.
 */
function initReturnSettlementCalculator() {
    const returnMileageInput = document.getElementById('return_mileage');
    const returnFuelInput = document.getElementById('return_fuel_level');
    const damageFeeInput = document.getElementById('damage_fee');
    const conditionSelect = document.getElementById('vehicle_condition');

    if (!returnMileageInput || !returnFuelInput) return;

    const startMileage = parseInt(returnMileageInput.dataset.startMileage || 0);
    const startFuel = parseInt(returnFuelInput.dataset.startFuel || 100);
    const allowedKm = parseInt(returnMileageInput.dataset.allowedKm || 1000);
    const excessFeeRate = parseFloat(returnMileageInput.dataset.excessRate || 12);
    const depositAmount = parseFloat(returnMileageInput.dataset.deposit || 5000);
    const lateHours = parseInt(returnMileageInput.dataset.lateHours || 0);
    const lateHourlyRate = 150.0;

    function updateSettlementUI() {
        const retMileage = parseInt(returnMileageInput.value || startMileage);
        const retFuel = parseInt(returnFuelInput.value || 100);
        const damageFee = parseFloat(damageFeeInput ? damageFeeInput.value || 0 : 0);

        // Mileage
        const drivenKm = Math.max(0, retMileage - startMileage);
        const excessKm = Math.max(0, drivenKm - allowedKm);
        const excessFee = excessKm * excessFeeRate;

        // Fuel (Deficit charged at ₹300 per 10%)
        const fuelDiff = Math.max(0, startFuel - retFuel);
        const fuelCharge = (fuelDiff / 10.0) * 300.0;

        // Late fee
        const lateFee = lateHours * lateHourlyRate;

        // Total Penalties
        const totalPenalties = excessFee + fuelCharge + lateFee + damageFee;

        let depositRefunded = 0;
        let additionalDue = 0;

        if (depositAmount >= totalPenalties) {
            depositRefunded = depositAmount - totalPenalties;
            additionalDue = 0;
        } else {
            depositRefunded = 0;
            additionalDue = totalPenalties - depositAmount;
        }

        updateElement('calc_driven_km', `${drivenKm} km`);
        updateElement('calc_excess_fee', `₹${excessFee.toFixed(2)} (${excessKm} km)`);
        updateElement('calc_fuel_charge', `₹${fuelCharge.toFixed(2)} (${fuelDiff}% drop)`);
        updateElement('calc_late_fee', `₹${lateFee.toFixed(2)} (${lateHours} hrs)`);
        updateElement('calc_damage_fee', `₹${damageFee.toFixed(2)}`);
        updateElement('calc_total_penalties', `₹${totalPenalties.toFixed(2)}`);
        updateElement('calc_deposit_refund', `₹${depositRefunded.toFixed(2)}`);
        updateElement('calc_additional_due', `₹${additionalDue.toFixed(2)}`);
    }

    returnMileageInput.addEventListener('input', updateSettlementUI);
    returnFuelInput.addEventListener('input', updateSettlementUI);
    if (damageFeeInput) damageFeeInput.addEventListener('input', updateSettlementUI);
    if (conditionSelect) conditionSelect.addEventListener('change', updateSettlementUI);

    // Initial run
    updateSettlementUI();
}

/**
 * 3. DASHBOARD CHARTS (Chart.js)
 */
function initDashboardCharts() {
    const revCanvas = document.getElementById('chartBranchRevenue');
    const statusCanvas = document.getElementById('chartFleetStatus');
    const catCanvas = document.getElementById('chartCategoryShare');

    if (!revCanvas && !statusCanvas && !catCanvas) return;

    fetch('/api/chart-data')
    .then(res => res.json())
    .then(payload => {
        if (payload.status !== 'success') return;
        const d = payload.data;

        // Branch Revenue Chart
        if (revCanvas && window.Chart) {
            new Chart(revCanvas, {
                type: 'bar',
                data: {
                    labels: d.branch_labels,
                    datasets: [{
                        label: 'Gross Rental Revenue (₹)',
                        data: d.branch_revenues,
                        backgroundColor: '#3b82f6',
                        borderRadius: 6
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: { callback: v => '₹' + v.toLocaleString('en-IN') }
                        }
                    }
                }
            });
        }

        // Fleet Status Donut Chart
        if (statusCanvas && window.Chart) {
            const st = d.fleet_status;
            new Chart(statusCanvas, {
                type: 'doughnut',
                data: {
                    labels: ['Available', 'Rented', 'Maintenance', 'Reserved'],
                    datasets: [{
                        data: [st.available || 0, st.rented || 0, st.maintenance || 0, st.reserved || 0],
                        backgroundColor: ['#10b981', '#3b82f6', '#f59e0b', '#8b5cf6']
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { position: 'bottom' } }
                }
            });
        }

        // Category Share Chart
        if (catCanvas && window.Chart) {
            new Chart(catCanvas, {
                type: 'polarArea',
                data: {
                    labels: d.category_labels,
                    datasets: [{
                        data: d.category_counts,
                        backgroundColor: [
                            'rgba(59, 130, 246, 0.7)',
                            'rgba(16, 185, 129, 0.7)',
                            'rgba(245, 158, 11, 0.7)',
                            'rgba(139, 92, 246, 0.7)',
                            'rgba(236, 72, 153, 0.7)',
                            'rgba(14, 165, 233, 0.7)'
                        ]
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { position: 'bottom' } }
                }
            });
        }
    })
    .catch(err => console.error("Chart data failed to load", err));
}

function updateElement(id, text) {
    const el = document.getElementById(id);
    if (el) el.innerText = text;
}
