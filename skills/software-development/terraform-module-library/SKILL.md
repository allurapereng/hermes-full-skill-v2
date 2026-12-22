---
name: terraform-module-library
description: 'Use when writing a reusable Terraform module layout.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [terraform, modules, iaC, terratest, tflint]
    triggers: [terraform module, reusable vpc module, terraform test]
    related_skills: [opentofu-migration]
---

# Terraform module library

Build and maintain a library of reusable Terraform modules: one predictable layout, documented
variables, pinned providers, examples, and tests.

## When to use

- Building reusable infrastructure components (VPC, RDS, EKS, storage) for a team or registry.
- Standardizing cloud resource provisioning or establishing organizational Terraform standards.
- Reviewing an existing module for missing validation, docs, examples, or outputs.
- Creating multi-cloud compatible modules (aws / azure / gcp directories).
- Bukan untuk: one-off root stacks that are never reused, Terraform state migration to OpenTofu
  (`opentofu-migration`), or live incident debugging of an applied stack.

## Alur

1. Pick the tree: `terraform-modules/<cloud>/<resource>/` with the fixed module skeleton.
2. Write `versions.tf` (pin Terraform + provider), `variables.tf` (description, type, default,
   validation), `main.tf`, `outputs.tf`, `README.md`.
3. Add `examples/complete/` that actually calls the module; keep it runnable.
4. Add `tests/module_test.go` (Terratest) or native `terraform test` `.tftest.hcl`.
5. Run fmt, validate, lint, and tests; fix until clean.
6. Tag every resource consistently via `merge({ Name = ... }, var.tags)`.
7. Document inputs/outputs and the module version (semver).

## Perintah nyata

```bash
# Skeleton
mkdir -p modules/vpc/{examples/complete,tests}
cd modules/vpc

# Format and validate
terraform fmt -recursive -check
terraform init -backend=false
terraform validate

# Native module tests (Terraform >= 1.6)
terraform test

# Static analysis
tflint --recursive
checkov -d . --framework terraform

# Terratest
cd tests && go test -v -timeout 30m ./...
```

Module layout:

```
module-name/
├── main.tf          # resources
├── variables.tf     # inputs with descriptions + validation
├── outputs.tf       # outputs for composition
├── versions.tf      # terraform + provider constraints
├── README.md
├── examples/
│   └── complete/{main.tf,variables.tf}
└── tests/module_test.go
```

Variable with validation:

```hcl
variable "cidr_block" {
  description = "IPv4 CIDR for the VPC."
  type        = string
  default     = "10.0.0.0/16"
  validation {
    condition     = can(cidrnetmask(var.cidr_block))
    error_message = "cidr_block must be a valid IPv4 CIDR."
  }
}
```

Conditional resource and tagging:

```hcl
resource "aws_internet_gateway" "main" {
  count  = var.create_internet_gateway ? 1 : 0
  vpc_id = aws_vpc.main.id
  tags   = merge({ Name = "${var.name}-igw" }, var.tags)
}
```

## Jebakan

- `terraform fmt -check` fails on generated examples; format the whole tree before CI.
- `terraform validate` needs `terraform init` (even with `-backend=false`) in a fresh checkout.
- Never hardcode provider versions loosely (`>= 5.0` only); pin a minimum and document the tested one.
- `count` with a mutable list of subnets re-creates resources when order changes; prefer
  `for_each` with stable keys (`for_each = toset(var.private_subnet_cidrs)` is still positional —
  use a map keyed by AZ or name).
- `merge()` lets a caller's `var.tags` overwrite `Name`; pass `Name` after `var.tags` if it must win.
- Missing `description` on variables fails documentation lint and review gates.
- Backend config belongs in the consumer root, not inside a reusable module.
- Do not commit `.terraform/`, state files, or lockfiles with credentials.

## Verifikasi

- `terraform fmt -recursive -check`, `terraform validate`, `terraform test` all exit 0.
- `examples/complete` runs `terraform plan` against a test account (or `terraform validate` if offline).
- tflint/checkov report no errors on the module itself (document accepted exceptions).
- Re-run the same command twice; output is identical.

## Sumber

- https://developer.hashicorp.com/terraform/language/modules/develop/structure
- https://developer.hashicorp.com/terraform/language/modules/develop
- https://developer.hashicorp.com/terraform/language/tests
- https://github.com/gruntwork-io/terratest
