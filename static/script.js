// Estimated payment calculator for farmer dashboard
document.addEventListener('DOMContentLoaded', function() {
    const cropSelect = document.getElementById('cropSelect');
    const quantityInput = document.getElementById('quantity');
    const estimatedDiv = document.getElementById('estimatedPayment');
    const paymentAmount = document.getElementById('paymentAmount');

    function calculatePayment() {
        const cropId = cropSelect.value;
        const quantity = parseFloat(quantityInput.value) || 0;
        const price = parseFloat(cropSelect.selectedOptions[0]?.dataset.price) || 0;
        
        if (cropId && quantity > 0 && price > 0) {
            const amount = quantity * price;
            paymentAmount.textContent = new Intl.NumberFormat('en-IN', {
                style: 'currency',
                currency: 'INR'
            }).format(amount);
            estimatedDiv.style.display = 'block';
        } else {
            estimatedDiv.style.display = 'none';
        }
    }

    if (cropSelect) {
        cropSelect.addEventListener('change', calculatePayment);
    }
    if (quantityInput) {
        quantityInput.addEventListener('input', calculatePayment);
    }

    // REMOVED: Auto-refresh was causing registration to fail
    // Auto-refresh MSP prices every 30 seconds (for demo)
    // setInterval(() => {
    //     location.reload();
    // }, 30000);
});

// Smooth scrolling for anchor links (but don't interfere with forms)
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth'
            });
        }
    });
});