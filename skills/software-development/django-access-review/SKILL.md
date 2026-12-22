---
name: django-access-review
description: 'Use when auditing Django or DRF object-level access.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
    tags: [django, drf, idor, authorization, access-control]
    triggers: [can user A read user B, django permission review, idor in drf]
    related_skills: [api-security, code-audit, hx-poc-idor-bola]
---

# Django access review

Investigation-driven authorization review for Django/DRF: find where the codebase answers
"Can User A access, modify, or delete User B's data?" and prove any gap by tracing the flow.

## When to use

- Reviewing Django or DRF code for access control gaps, IDOR, or object-level authorization.
- Confirming whether one user can read/modify/delete another user's data.
- Auditing list/detail endpoints, querysets, permission classes, or tenant scoping.
- Bukan untuk: generic scanner output (`vulnerability-scanner`), web-layer exploits beyond the
  Django stack (`api-security`), or writing the final PoC report (`hx-poc-idor-bola`).

## Alur

1. **Understand** how authorization works in THIS codebase (decorators, middleware, base
   classes, permission classes, mixins, managers, `get_queryset`).
2. **Ask questions** about a specific data flow: where does the resource ID enter, where is it
   used to fetch data, and what checks exist between the two?
3. **Trace code** to find where (or whether) access checks happen; if no check is visible, look
   for one you missed before calling it a bug.
4. **Report** only what you confirmed by investigation, with file:line and request path.

Checklist:

```
□ Where are permission checks implemented?
  - decorators (@login_required, @permission_required, custom)
  - middleware (TenantMiddleware, AuthorizationMiddleware)
  - base classes / permission classes / custom mixins
□ How are queries scoped?
  - custom managers, get_queryset() overrides, middleware query context
□ What's the ownership model?
  - user / organization / tenant / hierarchy / role-in-context
□ Which models hold user data and how are they reached by ID?
```

## Perintah nyata

```bash
# How auth is done in this codebase
grep -rn "permission_classes\|@login_required\|@permission_required" --include="*.py" | head -20

# Base classes views inherit from
grep -rn "class Base.*View\|class.*Mixin.*:" --include="*.py" | head -20

# Custom managers / queryset scoping
grep -rn "class.*Manager\|def get_queryset" --include="*.py" | head -20

# Ownership fields on models
grep -rn "owner\|user_id\|organization\|tenant" --include="models.py" | head -30

# DRF routers / urlpatterns that expose objects by pk
grep -rn "router.register\|path(.*<int:pk>\|re_path" --include="urls.py"

# Serializer fields that may leak ownership or nested data
grep -rn "class .*Serializer\|fields = \|depth = " --include="serializers.py" | head -30

# Run one targeted test if the project has a test for the endpoint
python manage.py test app.tests.test_api -v 2
```

Trace template for one endpoint:

```
URL:        GET /api/documents/<id>/
View:       DocumentViewSet.retrieve  (file:line)
Queryset:   Document.objects.filter(organization=request.user.organization)
Guard:      permission_classes=[IsAuthenticated]  (any object-level check?)
Result:     confirmed / not-a-bug / needs-runtime-check
```

## Jebakan

- `permission_classes=[IsAuthenticated]` only authenticates; it does not check object ownership.
- A scoped `get_queryset()` can still be bypassed by `get_object()` on a different manager,
  `Model.objects.get(pk=...)`, or a nested serializer queryset.
- `has_object_permission` is only called by DRF for detail routes; list endpoints rely on
  `get_queryset()` and may leak other users' rows.
- Custom actions (`@action`) and `@api_view` functions bypass ViewSet defaults unless they
  repeat the guard.
- Nested routes (`/orgs/<org_id>/docs/<pk>/`) may validate one level and forget the other.
- Serializer `depth` or nested ownership ids can leak data even when the object check passes.
- Middleware that sets tenant context must run before the queryset is evaluated; a missing
  thread-local silently returns unscoped data.
- Never report a gap without the full request path (auth user, URL, view, queryset, guard).

## Verifikasi

- Re-read the exact view path and confirm the guard runs before the object fetch.
- If possible, write a two-user test: user A requests user B's object; expect 404/403.
- Run the test and read its output; a passing test on user A's own object proves nothing.
- Re-run the same grep twice; the inventory must match.

## Sumber

- https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
- https://www.django-rest-framework.org/api-guide/permissions/
- https://docs.djangoproject.com/en/stable/topics/auth/default/
- https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html
