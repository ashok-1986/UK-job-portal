// Shortlist page JavaScript - save/unsave role functionality
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.save-role-form').forEach(function(form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            const formData = new FormData(form);
            const button = form.querySelector('.save-btn');
            const isSaved = button.classList.contains('saved');

            fetch(form.action, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
                    'X-Requested-With': 'XMLHttpRequest'
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'saved') {
                    button.classList.add('saved');
                    button.innerHTML = '<span class="save-icon">✓</span> Saved';
                    button.title = 'Saved to shortlist';
                    form.querySelector('input[name="action"]').value = 'unsave';
                } else if (data.status === 'unsaved') {
                    button.classList.remove('saved');
                    button.innerHTML = '<span class="save-icon">★</span> Save';
                    button.title = 'Save to shortlist';
                    form.querySelector('input[name="action"]').value = 'save';
                } else if (data.error) {
                    alert('Error: ' + data.error);
                }
            })
            .catch(err => {
                console.error('Save error:', err);
                alert('Failed to save. Please try again.');
            });
        });
    });
});