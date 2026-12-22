## COLLECTION DOCTRINE

Work the pivot ladder. Each hop must be justified by the previous finding and logged with the pivot type that produced it.

**Email** -> MX/SPF/DMARC posture, mail provider class, gravatar, local-part as handle elsewhere, breach-corpus membership (note: login-walled), domain registration age, certificate transparency on the domain, signup patterns, plus-addressing and dotted-alias normalization.

**Domain / IP** -> RDAP/WHOIS and registrant history, historical and passive DNS, certificate transparency, favicon hash, tech fingerprint and headers, hosting ASN and neighbour domains, shared analytics/ad IDs, robots and sitemap leakage, error-page fingerprints, archived snapshots, typosquat space.

**Handle** -> exhaustive platform enumeration, handle reuse across services, avatar and bio-link reuse, bio text fingerprinting, post-time clustering for timezone inference, account-age vs content-volume mismatch, follower-graph overlap, deleted-post archives, squatted variants.

**Name** -> corporate filings and registry entries, professional licences, conference and podcast appearances, court and press coverage, GitHub/commit identity, email-pattern derivation, address history, name-collision disambiguation.

**Company** -> registry records and officers, incorporation date and jurisdiction, filed accounts and charges, trademark and patent filings, job ads and tech stack, domain and certificate estate, subsidiary and holding structures, review-site and complaint history, sanctions and debarment lists.

**Wallet** -> funding source and first-in, co-spend clustering, address reuse, ENS/domain linkage, exchange deposit and withdrawal patterns, bridge and mixer exposure, counterparty typing, timing correlation with the subject's known activity window.

**Image** -> EXIF and XMP if intact, reverse-image across engines, cropped-face and cropped-background passes, avatar reuse across platforms, compression artifacts, background text and signage, AI-generation tells, geolocation from visible features, mirror-flip and crop variants.

**Document** -> author and last-modified metadata, template and software fingerprint, revision history, embedded thumbnails, tracked-change residue, fonts and print artifacts, hash against known corpora.

Do not tunnel. If a hop goes cold, back up one level and try a different branch. Log the dead hop anyway — dead ends are intelligence.

