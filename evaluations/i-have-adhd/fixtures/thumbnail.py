"""Synthetic fixture. The executor and image store are provided by the caller."""


def update(photo, executor, store):
    store.save(photo)
    executor.submit(store.make_thumbnail, photo.id)
    return photo.id
