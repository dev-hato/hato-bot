import { lstatSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const manifestPath = ".github/ci-sync.json";

function validateRelativePath(value) {
  if (
    !/^[A-Za-z0-9_.-]+(?:\/[A-Za-z0-9_.-]+)*$/.test(value) ||
    value.split("/").some((part) => [".", "..", ".git"].includes(part)) ||
    /^(?:scripts|\.github\/workflows)(?:\/|$)/.test(value)
  ) {
    throw new Error(`Unsafe relative path in CI sync contract: ${value}`);
  }
}

export function validateRegularFile(
  repositoryRoot,
  relativePath,
  optional = false,
) {
  validateRelativePath(relativePath);
  let currentPath = repositoryRoot;
  const parts = relativePath.split("/");

  for (const [index, part] of parts.entries()) {
    currentPath = join(currentPath, part);
    const metadata = lstatSync(currentPath, { throwIfNoEntry: !optional });
    if (!metadata) {
      return;
    }
    if (metadata.isSymbolicLink()) {
      throw new Error(`CI sync files must not use symlinks: ${relativePath}`);
    }
    if (
      index === parts.length - 1 ? !metadata.isFile() : !metadata.isDirectory()
    ) {
      throw new Error(`CI sync path is not a regular file: ${relativePath}`);
    }
  }
}

function validateUniqueStrings(values, name) {
  if (
    !Array.isArray(values) ||
    values.length === 0 ||
    values.some((value) => typeof value !== "string" || value.length === 0)
  ) {
    throw new Error(`${name} must be a non-empty array of strings`);
  }
  if (new Set(values).size !== values.length) {
    throw new Error(`${name} must not contain duplicates`);
  }
}

export function validateCiSyncContract(repositoryRoot = process.cwd()) {
  const root = resolve(repositoryRoot);
  if (!lstatSync(root).isDirectory()) {
    throw new Error(
      "CI sync repository root must be a directory, not a symlink",
    );
  }
  validateRegularFile(root, manifestPath);
  const manifest = JSON.parse(readFileSync(join(root, manifestPath), "utf8"));
  if (
    manifest === null ||
    typeof manifest !== "object" ||
    Array.isArray(manifest) ||
    Object.keys(manifest).some(
      (key) => !["files", "excludeWorkflows", "schemaVersion"].includes(key),
    )
  ) {
    throw new Error(
      "CI sync contract must contain schemaVersion, files and excludeWorkflows only",
    );
  }
  if (manifest.schemaVersion !== 1) {
    throw new Error(
      `Unsupported CI sync schemaVersion: ${manifest.schemaVersion}`,
    );
  }

  validateUniqueStrings(manifest.files, "files");
  validateUniqueStrings(manifest.excludeWorkflows, "excludeWorkflows");
  if (
    !manifest.files.includes("go.mod") ||
    !manifest.files.includes("go.sum")
  ) {
    throw new Error("CI sync contract must include both go.mod and go.sum");
  }
  for (const file of manifest.files) {
    if (
      [
        "pyproject.toml",
        "package.json",
        "package-lock.json",
        manifestPath,
      ].includes(file)
    ) {
      throw new Error("Unsafe relative path in CI sync contract: " + file);
    }
    validateRegularFile(root, file);
  }
  for (const pattern of manifest.excludeWorkflows) {
    if (!/^[A-Za-z0-9_.*-]+\.ya?ml$/.test(pattern)) {
      throw new Error(`Unsafe workflow filename pattern: ${pattern}`);
    }
  }
  return manifest;
}

if (
  process.argv[1] &&
  pathToFileURL(resolve(process.argv[1])).href === import.meta.url
) {
  try {
    const manifest = validateCiSyncContract(process.argv[2]);
    console.log(`Validated CI sync contract (${manifest.files.length} files)`);
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
