$(document).ready(function() {
    // Sample data button functionality
    $('#loadSampleBtn').click(function() {
        // Show loading animation
        $('form').addClass('loading');
        
        setTimeout(function() {
            // This is sample data - replace with actual sample data for your feature set
        const sampleData = {
                // Replace these with actual feature names and sample values that match your model
                'feature1': 0.75,
                'feature2': 1.23,
                'feature3': 0.88,
                'feature4': 0.45,
                'feature5': 1.02,
                'feature6': 0.33,
                'feature7': 1.56,
                'feature8': 0.91,
                'feature9': 1.76,
                'feature10': 0.63,
            // Add more features as needed
        };
        
        // Fill the form with sample data
        for (const [feature, value] of Object.entries(sampleData)) {
            if ($(`#${feature}`).length) {
                $(`#${feature}`).val(value);
            }
        }
            
            // Remove loading animation
            $('form').removeClass('loading');
            
            // Show success message
            showNotification('Sample data loaded successfully', 'success');
        }, 800);
    });
    
    // Form validation with improved visual feedback
    $('#predictionForm').submit(function(e) {
        let isValid = true;
        let firstInvalidField = null;
        
        // Remove all existing validation messages
        $('.invalid-feedback').remove();
        
        // Check if all required fields are filled
        $(this).find('input[required]').each(function() {
            if ($(this).val() === '') {
                isValid = false;
                $(this).addClass('is-invalid');
                
                // Add error message
                $(this).after('<div class="invalid-feedback">This field is required</div>');
                
                // Store first invalid field for focus
                if (!firstInvalidField) {
                    firstInvalidField = $(this);
                }
            } else if (isNaN(parseFloat($(this).val()))) {
                isValid = false;
                $(this).addClass('is-invalid');
                
                // Add error message
                $(this).after('<div class="invalid-feedback">Please enter a valid number</div>');
                
                // Store first invalid field for focus
                if (!firstInvalidField) {
                    firstInvalidField = $(this);
                }
            } else {
                $(this).removeClass('is-invalid').addClass('is-valid');
            }
        });
        
        if (!isValid) {
            e.preventDefault();
            
            // Focus on first invalid field
            if (firstInvalidField) {
                firstInvalidField.focus();
            }
            
            // Show error message
            showNotification('Please fix the errors in the form', 'danger');
        } else {
            // Show loading message on form submission
            $('#predictionForm button[type="submit"]').html('<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Processing...');
            $('#predictionForm button[type="submit"]').prop('disabled', true);
        }
    });
    
    // Add input event listeners for real-time validation
    $('input[required]').on('input', function() {
        if ($(this).val() === '') {
            $(this).removeClass('is-valid').addClass('is-invalid');
        } else if (isNaN(parseFloat($(this).val()))) {
            $(this).removeClass('is-valid').addClass('is-invalid');
        } else {
            $(this).removeClass('is-invalid').addClass('is-valid');
        }
    });
    
    // Helper function to show notifications
    function showNotification(message, type) {
        // Remove any existing notifications
        $('.notification').remove();
        
        // Create notification element
        const notification = $(`
            <div class="notification alert alert-${type} alert-dismissible fade show" role="alert">
                <i class="bi ${type === 'success' ? 'bi-check-circle' : 'bi-exclamation-triangle'} me-2"></i>
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
            </div>
        `);
        
        // Add to the page
        notification.css({
            'position': 'fixed',
            'top': '20px',
            'right': '20px',
            'z-index': '1050',
            'max-width': '350px',
            'box-shadow': '0 5px 15px rgba(0, 0, 0, 0.1)'
        });
        
        $('body').append(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(function() {
            notification.alert('close');
        }, 5000);
    }
    
    // Help tooltips
    $('[data-bs-toggle="tooltip"]').tooltip();
    
    // Animation for cards on hover
    $('.card').hover(
        function() {
            $(this).find('.card-header').css('background-color', '#f8fafc');
        },
        function() {
            $(this).find('.card-header').css('background-color', '#ffffff');
        }
    );
}); 