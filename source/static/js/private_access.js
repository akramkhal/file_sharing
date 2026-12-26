function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}


function makeUserRow(user) {
    let li = document.createElement('li');
    li.className = 'list-group-item d-flex justify-content-between align-items-center';

    let link = document.createElement('a');
    link.href = user.profile_url;
    link.textContent = user.username;

    let button = document.createElement('button');
    button.type = 'button';
    button.className = 'btn btn-sm btn-outline-danger remove-user';
    button.dataset.url = user.remove_url;
    button.textContent = 'удалить';
    button.addEventListener('click', onRemoveClick);

    li.append(link, button);
    return li;
}


function onAddSubmit(event) {
    event.preventDefault();
    let form = event.currentTarget;
    let errorBox = document.getElementById('add-user-error');
    errorBox.textContent = '';

    let xhr = new XMLHttpRequest();
    xhr.onload = function () {
        let data = JSON.parse(this.response);
        if (this.status !== 201) {
            errorBox.textContent = data.error;
            return;
        }
        document.getElementById('private-users').append(makeUserRow(data));
        form.reset();
    };
    xhr.open('POST', form.dataset.url);
    xhr.setRequestHeader('Content-Type', 'application/json');
    xhr.setRequestHeader('X-CSRFToken', getCookie('csrftoken'));
    xhr.send(JSON.stringify({username: form.username.value}));
}


function onRemoveClick(event) {
    let button = event.currentTarget;
    let xhr = new XMLHttpRequest();
    xhr.onload = function () {
        if (this.status !== 200) {
            console.log('Ошибка:', this.status, this.response);
            return;
        }
        button.closest('li').remove();
    };
    xhr.open('POST', button.dataset.url);
    xhr.setRequestHeader('X-CSRFToken', getCookie('csrftoken'));
    xhr.send();
}


window.addEventListener('load', function () {
    document.getElementById('add-user-form').addEventListener('submit', onAddSubmit);
    let buttons = document.querySelectorAll('.remove-user');
    for (let button of buttons) {
        button.addEventListener('click', onRemoveClick);
    }
});
