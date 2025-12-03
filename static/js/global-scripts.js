// Global JavaScript for Smart Education System

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize all popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Add fade-in animation to cards
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
        card.classList.add('fade-in');
    });
    
    // Add slide animations to sections
    const sections = document.querySelectorAll('.slide-in-left, .slide-in-right');
    sections.forEach((section, index) => {
        section.style.animationDelay = `${index * 0.1}s`;
    });
    
    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Form validation enhancements
    const forms = document.querySelectorAll('.needs-validation');
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
    
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        if (!alert.classList.contains('alert-persistent')) {
            setTimeout(() => {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }, 5000);
        }
    });
    
    // Loading spinner for buttons (exclude form submit buttons to prevent interference)
    const buttons = document.querySelectorAll('button[type="submit"]:not(.form-submit)');
    buttons.forEach(button => {
        button.addEventListener('click', function() {
            // Only apply loading spinner to non-form buttons
            if (!this.closest('form')) {
                const originalText = this.innerHTML;
                this.innerHTML = '<span class="loading-spinner"></span> Processing...';
                this.disabled = true;
                
                // Reset button after 3 seconds (simulating processing)
                setTimeout(() => {
                    this.innerHTML = originalText;
                    this.disabled = false;
                }, 3000);
            }
        });
    });
    
    // Dark mode toggle functionality
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            document.body.classList.toggle('dark-mode');
            
            // Save preference to localStorage
            if (document.body.classList.contains('dark-mode')) {
                localStorage.setItem('theme', 'dark');
            } else {
                localStorage.setItem('theme', 'light');
            }
        });
    }
    
    // Apply saved theme preference
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        document.body.classList.add('dark-mode');
    }
    
    // Enhanced search functionality
    const searchInputs = document.querySelectorAll('.search-input');
    searchInputs.forEach(input => {
        input.addEventListener('keyup', function(e) {
            if (e.key === 'Enter') {
                const searchTerm = this.value.trim();
                if (searchTerm.length > 2) {
                    // Show loading indicator
                    const searchButton = this.parentElement.querySelector('.search-button');
                    if (searchButton) {
                        searchButton.innerHTML = '<span class="loading-spinner"></span>';
                    }
                    
                    // In a real application, you would send this to the server
                    console.log('Searching for:', searchTerm);
                    
                    // Simulate search delay
                    setTimeout(() => {
                        if (searchButton) {
                            searchButton.innerHTML = '<i class="fas fa-search"></i>';
                        }
                    }, 1000);
                }
            }
        });
    });
    
    // Confirmation for delete actions
    const deleteButtons = document.querySelectorAll('.delete-confirm');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const message = this.dataset.confirmMessage || 'Are you sure you want to delete this item?';
            const confirmation = confirm(message);
            if (confirmation) {
                // Create a form and submit it
                const form = document.createElement('form');
                form.method = 'POST';
                form.action = this.href;
                
                // Add CSRF token if available
                const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]');
                if (csrfToken) {
                    const tokenInput = document.createElement('input');
                    tokenInput.type = 'hidden';
                    tokenInput.name = 'csrfmiddlewaretoken';
                    tokenInput.value = csrfToken.value;
                    form.appendChild(tokenInput);
                }
                
                document.body.appendChild(form);
                form.submit();
            }
        });
    });
    
    // File input enhancement
    const fileInputs = document.querySelectorAll('.custom-file-input');
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            const fileName = this.files[0] ? this.files[0].name : 'Choose file';
            const label = this.nextElementSibling;
            if (label && label.classList.contains('custom-file-label')) {
                label.innerHTML = fileName;
            }
        });
    });
    
    // Responsive sidebar toggle
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('sidebar');
    const mainContent = document.getElementById('mainContent');
    
    if (sidebarToggle && sidebar && mainContent) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('collapsed');
            mainContent.classList.toggle('expanded');
            
            // Rotate the toggle icon
            this.querySelector('i').classList.toggle('fa-rotate-90');
        });
    }
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        // Ctrl+Shift+S for search
        if (e.ctrlKey && e.shiftKey && e.key === 'S') {
            e.preventDefault();
            const searchInput = document.querySelector('.search-bar input');
            if (searchInput) {
                searchInput.focus();
            }
        }
        
        // Ctrl+Shift+D for dark mode toggle
        if (e.ctrlKey && e.shiftKey && e.key === 'D') {
            e.preventDefault();
            document.body.classList.toggle('dark-mode');
            if (document.body.classList.contains('dark-mode')) {
                localStorage.setItem('theme', 'dark');
            } else {
                localStorage.setItem('theme', 'light');
            }
        }
    });
    
    // Show/hide forms functionality
    // Trainer form
    const showTrainerFormBtn = document.getElementById('showTrainerForm');
    const hideTrainerFormBtn = document.getElementById('hideTrainerForm');
    const trainerFormContainer = document.getElementById('trainerFormContainer');
    
    if (showTrainerFormBtn && trainerFormContainer) {
        showTrainerFormBtn.addEventListener('click', function() {
            trainerFormContainer.style.display = 'block';
            this.style.display = 'none';
        });
    }
    
    if (hideTrainerFormBtn && trainerFormContainer) {
        hideTrainerFormBtn.addEventListener('click', function() {
            trainerFormContainer.style.display = 'none';
            if (showTrainerFormBtn) {
                showTrainerFormBtn.style.display = 'inline-block';
            }
        });
    }
    
    // Student form
    const showStudentFormBtn = document.getElementById('showStudentForm');
    const hideStudentFormBtn = document.getElementById('hideStudentForm');
    const studentFormContainer = document.getElementById('studentFormContainer');
    
    if (showStudentFormBtn && studentFormContainer) {
        showStudentFormBtn.addEventListener('click', function() {
            studentFormContainer.style.display = 'block';
            this.style.display = 'none';
        });
    }
    
    if (hideStudentFormBtn && studentFormContainer) {
        hideStudentFormBtn.addEventListener('click', function() {
            studentFormContainer.style.display = 'none';
            if (showStudentFormBtn) {
                showStudentFormBtn.style.display = 'inline-block';
            }
        });
    }
    
    // Material form
    const showMaterialFormBtn = document.getElementById('showMaterialForm');
    const hideMaterialFormBtn = document.getElementById('hideMaterialForm');
    const materialFormContainer = document.getElementById('materialFormContainer');
    
    if (showMaterialFormBtn && materialFormContainer) {
        showMaterialFormBtn.addEventListener('click', function() {
            materialFormContainer.style.display = 'block';
            this.style.display = 'none';
        });
    }
    
    if (hideMaterialFormBtn && materialFormContainer) {
        hideMaterialFormBtn.addEventListener('click', function() {
            materialFormContainer.style.display = 'none';
            if (showMaterialFormBtn) {
                showMaterialFormBtn.style.display = 'inline-block';
            }
        });
    }
    
    // Video form
    const showVideoFormBtn = document.getElementById('showVideoForm');
    const hideVideoFormBtn = document.getElementById('hideVideoForm');
    const videoFormContainer = document.getElementById('videoFormContainer');
    
    if (showVideoFormBtn && videoFormContainer) {
        showVideoFormBtn.addEventListener('click', function() {
            videoFormContainer.style.display = 'block';
            this.style.display = 'none';
            if (hideVideoFormBtn) {
                hideVideoFormBtn.style.display = 'inline-block';
            }
        });
    }
    
    if (hideVideoFormBtn && videoFormContainer) {
        hideVideoFormBtn.addEventListener('click', function() {
            videoFormContainer.style.display = 'none';
            if (showVideoFormBtn) {
                showVideoFormBtn.style.display = 'inline-block';
            }
            this.style.display = 'none';
        });
    }
    
    // Course form
    const showCourseFormBtn = document.getElementById('showCourseForm');
    const hideCourseFormBtn = document.getElementById('hideCourseForm');
    const courseFormContainer = document.getElementById('courseFormContainer');
    
    if (showCourseFormBtn && courseFormContainer) {
        showCourseFormBtn.addEventListener('click', function() {
            courseFormContainer.style.display = 'block';
            this.style.display = 'none';
        });
    }
    
    if (hideCourseFormBtn && courseFormContainer) {
        hideCourseFormBtn.addEventListener('click', function() {
            courseFormContainer.style.display = 'none';
            if (showCourseFormBtn) {
                showCourseFormBtn.style.display = 'inline-block';
            }
        });
    }

});