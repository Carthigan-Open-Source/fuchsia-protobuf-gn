import subprocess
import os

gn_in = open("BUILD.input.gn", "rb")
gn_file = gn_in.read()
gn_in.close()


def get_files(paths, exclude=[]):
    cmd = ["git", "ls-files", "--"]
    for ex in exclude:
        cmd.append(":!%s" % ex)
    cmd.extend(paths)
    git_ls = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        cwd=os.path.join(os.environ["FUCHSIA_DIR"], "third_party", "protobuf"))
    sed1 = subprocess.Popen(
        ["sed", "s/^/\"/"], stdin=git_ls.stdout, stdout=subprocess.PIPE)
    return subprocess.check_output(["sed", "s/$/\",/"], stdin=sed1.stdout)


gn_file = gn_file.replace(
    b"PROTOBUF_LITE_PUBLIC",
    get_files(
        [
        "src/google/protobuf/*.h",
        "src/google/protobuf/*.inc"
        ],
        exclude=["*/compiler/*", "*/testing/*", "*/util/*"]))
gn_file = gn_file.replace(
    b"PROTOBUF_FULL_PUBLIC",
    get_files(
        [
        "src/google/protobuf/*.h",
        "src/google/protobuf/*.inc"
        ],
        exclude=["*/compiler/*", "*/testing/*"]))
gn_file = gn_file.replace(
    b"PROTOC_LIB_SOURCES",
    get_files(
        ["src/google/protobuf/compiler/*.cc"],
        exclude=["*/main.cc", "*test*", "*mock*"]))

gn_out = open("BUILD.gn", "wb")
gn_out.write(
    b"# THIS FILE IS GENERATED FROM BUILD.input.gn BY gen.py\n# EDIT BUILD.input.gn FIRST AND THEN RUN gen.py\n#\n#\n"
)
gn_out.write(gn_file)

try:
  cmd = ["fx", "format-code", "--files=BUILD.gn"]
  subprocess.check_output(cmd, text=True)
except subprocess.CalledProcessError as e:
  print(f"Error formatting BUILD.gn: {e}")
