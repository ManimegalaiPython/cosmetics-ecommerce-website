// Initialize AOS
AOS.init({
    duration: 800,
    once: true,
    offset: 100
});

// Search form validation (optional)
document.querySelector('.nav-search form')?.addEventListener('submit', function(e) {
    const input = this.querySelector('input');
    if (input.value.trim() === '') {
        e.preventDefault();
        alert('Please enter a search term');
    }
});

// Mobile menu toggle (if needed later)
// You can add a hamburger icon for mobile if desired