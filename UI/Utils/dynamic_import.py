import importlib.util
import os


def is_python_file(file_name):
    return file_name.endswith('.py') and not file_name.startswith('__')


def get_python_files(folder_path):
    python_files = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if is_python_file(file):
                python_files.append(os.path.join(root, file))
    return python_files


def import_module(file_path):
    module_name = os.path.basename(file_path)[:-3]
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def get_subclasses(base, module):
    subclasses = []
    for name, obj in vars(module).items():
        if isinstance(obj, type) and issubclass(obj, base) and obj is not base:
            subclasses.append(obj)
    return subclasses


def get_all_subclasses(path, class_name):
    python_files = get_python_files(path)
    all_subclasses = []
    for file in python_files:
        module = import_module(file)
        subclasses = get_subclasses(class_name, module)
        all_subclasses.extend(subclasses)
    return all_subclasses
