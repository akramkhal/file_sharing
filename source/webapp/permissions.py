from webapp.models import Access


def is_owner(user, file):
    return user.is_authenticated and file.author_id == user.pk


def can_edit(user, file):
    return is_owner(user, file) or user.has_perm('webapp.change_file')


def can_delete(user, file):
    return is_owner(user, file) or user.has_perm('webapp.delete_file')


def can_view_all(user):
    return (user.has_perm('webapp.view_file')
            or user.has_perm('webapp.change_file')
            or user.has_perm('webapp.delete_file'))


def can_view(user, file):
    if file.access == Access.PUBLIC or is_owner(user, file):
        return True
    if can_view_all(user):
        return True
    if file.access == Access.PRIVATE and user.is_authenticated:
        return file.private_users.filter(pk=user.pk).exists()
    return False
