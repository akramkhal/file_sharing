def is_owner(user, file):
    return user.is_authenticated and file.author_id == user.pk


def can_edit(user, file):
    return is_owner(user, file) or user.has_perm('webapp.change_file')


def can_delete(user, file):
    return is_owner(user, file) or user.has_perm('webapp.delete_file')
