import sys
import pkg_resources

print("Python version:", sys.version)
print("\nInstalled packages:")
installed_packages = sorted(["%s==%s" % (i.key, i.version) for i in pkg_resources.working_set])
for pkg in installed_packages:
    print(pkg)
