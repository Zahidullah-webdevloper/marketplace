document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('form[data-confirm]').forEach((form) => {
        form.addEventListener('submit', (event) => {
            if (!window.confirm(form.dataset.confirm || 'Are you sure?')) event.preventDefault();
        });
    });
    document.querySelectorAll('input, textarea, select').forEach((field) => {
        if (!field.classList.contains('form-control') && !field.classList.contains('form-select') && field.type !== 'checkbox' && field.type !== 'file' && field.type !== 'hidden') {
            field.classList.add('form-control');
        }
    });
});
