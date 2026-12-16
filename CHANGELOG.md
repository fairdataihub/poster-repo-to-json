# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.42.2] - 2026-12-16

### Changed
- The creator name checks (`creator_name_is_junk`, `split_name_affiliation`,
  `same_author` and their helpers) and the keyword splitter (`split_subject`) moved
  to fair-ly-accurate 0.9.0 (`fairly.people`, `fairly.subjects`), so
  envision-discovery cleans creators and keywords with the same code.
  `field_normalize` imports them under the old names. `fair-ly-accurate>=0.9.0`.

## [0.42.1] - 2026-12-16

### Changed
- The license policy has one copy now, `fairly.licenses` (fair-ly-accurate 0.8.0).
  `license_policy.py` imports the allowed/blocked lists, normalization and classifier
  from it and keeps only the poster content stripping. `_normalize_license_id`, the
  vendored poster2json rights functions and `normalize_licenses.py` use it too.
  `fair-ly-accurate>=0.8.0`.

## [0.42.0] - 2026-10-30

Fixes for the issues of Dorian's corpus metadata audit (2026-10-30), each by a general
rule, repaired in the delivered corpus with `repair_from_deposit.py` and
`fix_publishers.py`. The text repairs live in fair-ly-accurate 0.6.0 (`fairly.repair`).

### Fixed
- **Creators with names in non-Latin scripts were dropped.** `creator_name_is_junk` required
  two consecutive Latin letters, so "李, 杰", "Попова" or "野中, 雄司" counted as junk and
  records were left with no creators. A real name is now a word in any script
  (`fairly.repair.has_word`); bare initials ("M., A") still are not. A work-package team
  ("WP3 Dissemination, communication and outreach") that is a deposit's only creator stays,
  as an organization. 17 records got their creators back; one whose deposit names only "N/A" stays without.
- **Empty and template titles take the deposit title.** An extraction title that is a template
  placeholder ("Main Poster Title", "Poster Title", "Unknown") was dropped with no fallback;
  `replace_bad_llm_title` now fills an empty, missing or placeholder title from a reasonable
  deposit title. A title stored as a bare string becomes `{"title": ...}`
  (`normalize_title_entries`). 11 empty or template titles filled; 1 bare-string title fixed.
- **Text damaged by PDF extraction is repaired from the deposit.** Extracted titles, subjects,
  publishers, conference names, funders and affiliation names had lost accents ("Analise",
  "Baden-Wurttemberg") or carried U+FFFD where the PDF font drew a ligature (U+FFFD for "ti" in "estimation",
  "Federation University"). When the deposit's title or description holds the same words,
  only the damaged words take the deposit's letters, in the extraction's own case
  (`repair_from_reference`); clean text is never restyled. Any U+FFFD left, in any text, is
  filled with the ligature letters that make a word of the deposits' own vocabulary
  (`repair_ligatures`). A title that lost a space the deposit has takes the deposit's spacing.
  2,662 values repaired in about 1,600 records, Dorian's flagged titles, publishers, conference names, subjects and funders among them.
- **Affiliations whose name is a URL** (`fix_url_affiliations`): a ROR URL becomes the
  affiliation it identifies, named by ROR (the depositor's URL wins over another for the same
  person); an ORCID or GND URL is the person's own id and moves to `nameIdentifiers`; a
  homepage or project site is dropped. Repeated `nameIdentifiers` are merged. 174 records, Dorian's 36 URL entries among them.
- **Repeated subjects** that differ in case or spacing ("Computational biology",
  "Computational  Biology") are merged (`dedup_subjects`). 6 records.
- **A funder named as the poster's own title** is dropped (`drop_junk_funding`); a deposit's
  own funding sentence is kept in the backfill (`acknowledgements=False`). 4 funders dropped (a poster title, letterless numbers).
- **A DOI with trailing punctuation** ("10.5194/egusphere-egu24-2538,") is trimmed. A Zenodo
  record with no DOI gets `10.5281/zenodo.<id>` only when DataCite has it registered for the
  record: the 11 records Dorian listed (2014 uploads) have none (doi.org 404), so none was added.

### Changed
- **A record on an institutional Figshare portal takes the publisher the portal registered
  with DataCite** (`fix_publishers.py --cache-dir`), with its identifier when DataCite has one:
  the portal is the publisher of record ("UL Research Institutes", "Loughborough University").
  Records on figshare.com and Zenodo keep the poster's own publisher. 2,219 records (1,660 pre-2025, 559 in 2025), the 2 ULRI records among them.
- Requires fair-ly-accurate 0.6.0 or later (`fairly.repair`).

### Not changed, by evidence
- 370 Zenodo records list an external DOI first: the depositor registered an existing DOI with
  Zenodo, which shows it as the record's DOI. Correct as is.
- Many "encoding" flags were clean text: uppercase Portuguese ("EDUCAÇÃO") and curly
  apostrophes are valid NFC.
- "Library & Researcher Information Services" on 27063577 is printed on the poster, so the
  affiliation stays.

## [0.41.1] - 2026-10-29

### Fixed
- **One institution listed twice for one person is merged** (`field_normalize.dedup_affiliations`,
  used by `audit_identifiers.py --fix`). An id attached to one of two copies of the same name
  left "Yamagata University" once with its ROR id and once without. Entries with the same
  words (case and spacing aside) now become the one that carries the id, at the first one's
  place; entries whose ids differ stay apart. The fix pass used to merge only entries that
  were identical, id included. Found by Dorian's audit of the delivered blob: 745 duplicates
  in 458 pre-2025 records (44 in 17 Figshare records, 701 in 441 Zenodo records). All of them
  were already there before 0.40.0 (34 already in the July snapshot, the rest added between
  then and October 23); none in the 2025 corpus.

## [0.41.0] - 2026-10-26

An adversarial review of 0.40.0 found that the October 23 repair itself made wrong changes,
and that the July synonym maps and geocoding damaged more fields than affiliations. All of it
was re-run from the pre-October backups and delivered again.

### Fixed
- **The identity rule now comes from fair-ly-accurate 0.5.0, plus the ROR names.**
  `field_normalize.IdentityRule` (`load_identity_rule`) replaces the copy of the rule in this
  repo. The old rule treated every ROR place word as droppable, and ROR place words included
  "Harvard", "Stanford", "National" and "State", so it let "Harvard University" stand for
  "Stanford University" and "Ohio State" for "Iowa State". Two exact ROR names of different
  organizations now always differ ("Washington University" vs "University of Washington").
- **Affiliation restore uses the pre-merge snapshot as evidence.** 0.40.0 restored any
  affiliation equal to a lossy canonical from the creator's sources, also in the 2025 corpus,
  where the map was never applied, and could take a co-author's wording: it wrote
  "Wroclaw University of Environmental and Life Sciences" over "Wroclaw University of
  Economics and Business" and "Mayo Clinic in Florida" over "Mayo Clinic Libraries,
  Rochester". `restore_lossy_affiliation_merges.py` now needs `--snapshot-dir`: an affiliation
  is renamed back only when the snapshot shows the creator's own pre-merge wording, the rename
  changes the organization, and no source has the current name. The restored entry takes the
  snapshot entry's ROR id; another id stays only when the restored name is one of that ROR
  record's names. Re-run from the pre-October backups: 11,217 affiliations restored in 5,538 pre-2025 records (10,324 paired through the map, 893 by position in an unchanged list); 8,792 harmless renames kept; 486 restored entries took their snapshot ROR id.
- **DataCite people are matched one to one** (`backfill_datacite_ror_affiliations.py`): a
  local "Smith, J." no longer takes both "Smith, John"'s and "Smith, Jane"'s affiliations.
  ROR ids in any spelling are normalized; a person never gets the same id twice; an inactive id
  is replaced by its single active successor; contributors are covered; every skip is counted;
  404s are re-asked after 30 days; requests stay under 10 per second. Re-run from the pre-October backups: 15,372 ROR affiliations added or identified in 5,921 records (6,859 pre-2025, 8,513 in 2025); 274 ambiguous people skipped. Multi-word surnames the Figshare converter flipped ("Trnka, Anika Correll" for "Correll Trnka, Anika") and authors listed twice now match.
- **Funder merges that named another funder are undone** (`restore_lossy_funder_merges.py`):
  "National Research Fund" had become "U.S. National Science Foundation", "Genome Canada ..."
  "Canadian Institutes of Health Research". Each funding list is compared with the funding
  the deposit registered with DataCite (Zenodo) or the snapshot (Figshare). 452 funder names restored in 427 pre-2025 records (the funder map was applied to pre-2025 only).
- **Publisher merges that named another organization are undone, and a Figshare poster
  without a printed publisher names its repository's registered publisher**
  (`fix_publishers.py`): "Figshare" becomes "UL Research Institutes" on ULRI's portal. The
  merge now passes the deposit's repository to the publisher fallback, so a portal DOI or a
  Handle no longer keeps a junk publisher. 3,886 pre-2025 publishers restored; 415 Figshare records (235 pre-2025, 180 in 2025) now name their registered publisher.
- **Identifiers must name their own text's organization** (`audit_identifiers.py --fix`): a ROR
  or Crossref Funder id whose organization is not the one its name means (older fuzzy matches,
  merges that renamed text but kept the id: "University College London" with the University
  of London's id) is replaced by the exact ROR match of the name or removed. A placeholder
  funder name ("Unknown Funder") with a resolvable id takes the ROR display name. Affiliation ids: 60 removed, 54 replaced by the exact match, 10 duplicate entries a removal left behind merged; 4 placeholder funder names named. With `--cache-dir`, ids the record's DOI registered with DataCite (and the successors of retired ones) are never changed: 70 affiliation ids and 45 funder ids whose names differ from their current ROR names (renamed organizations such as "St George's, University of London" in City St George's) are kept.
- **Conference locations are geocoded only when verified**
  (`conference_location_geocode.py`, fair-ly-accurate `verify_place`): the place must be a
  place (or a venue in a city the text names), named in the text, in any country or US state
  the text names, and not a bare name another country shares ("Cambridge"). The first version
  took Nominatim's guess as is: "Conference Location" became "Nizhniy Arkhyz, Russia", "CERN"
  "Chern, Russia", "Ithaca, NY, U.S.A." "Sydney, Australia", and a city without a city-level
  answer its region ("Pisa, Italy" -> "Tuscany, Italy"). `--repair` resets each record from
  its own source text; poster template text ("Conference Location") is removed. 2,649 distinct location strings verified (13,776 posters); 1,631 records repaired (1,351 pre-2025, 280 in 2025), 29 template locations removed.
- **The subject surface merge keeps acronyms and -ss words apart**
  (`build_subject_surface_map.py`): its plural stem had folded "NGSS" into "NGS", "TES" into
  "TESS", "CDS" into "CDSS" and "mas" into "mass"; `--repair-corpus` undoes them. 111 subjects restored in 107 records.
- `restore_lossy_funder_merges.py` and the affiliation restore never put back a junk
  wording a later cleanup removed on purpose ("1", "n/a").
- Source lookups list the extraction directory once (`corpus_index.py`); a glob per record
  made a corpus pass take hours on a busy disk.

### Changed
- Requires fair-ly-accurate 0.5.0 or later (`field_normalize.IdentityRule`,
  `conference_location_geocode.py`).

### Delivered
Re-run from the pre-2026-10-23 backups (`merged.bak-20261023-affil`), in this order:
affiliation restore, funder restore, publisher restore, identifier repair, subject repair,
DataCite ROR affiliations, registrant publishers, verified geocoding. Every repair was
checked idempotent, and a schema check found no record with new errors. Synced to
`poster_index_19860101-20241231/merged` (6,990 files) and
`poster_index_20250101-20251231/merged` (1,508 files) on 2026-10-26, no deletions; the
previous corpus is kept as `merged.bak-20261026`. This replaces the 0.40.0 delivery.

## [0.40.0] - 2026-10-23

### Fixed
- **Affiliation synonym merges no longer change which organization is meant.** The affiliation
  synlustre map sends each variant to its cluster's most frequent name, and a short, generic
  name absorbed specific ones: on posters.science/discover/21939 the printed "Library &
  Researcher Information Services" (UL Research Institutes) showed as "Library". The same map
  sent "The Hockaday School" to "The Hotchkiss School", "Eurofins (France)" to "Euro-Funding"
  and "Key Laboratory" to the typo "Kay Laboratory". New `affiliation_merge_is_lossy` in
  `field_normalize` flags a remap whose canonical drops or adds an identifying word; place
  names (from the ROR dump, `load_geo_tokens`), address words, stopwords, numbers and
  parenthesized acronyms do not count. About half of the 13,582 remaps in the July map are
  lossy.
  - `build_synlustre.py` and `apply_synlustre.py` require `--ror-data` for affiliations and
    never store or apply a lossy remap.
  - `restore_lossy_affiliation_merges.py` repairs the delivered corpus: an affiliation equal
    to the canonical of a lossy remap goes back to the creator's own wording, found in the
    pre-merge snapshot, the deposit or the extraction. A source that itself says the
    canonical is left alone. Delivered 2026-10-23: 11,831 affiliations restored in 6,066
    records (10,062 pre-2025, 1,769 in 2025).

### Added
- **Registrant ROR affiliations from DataCite, for Figshare and Zenodo.** Figshare's API has no
  affiliations, and DataCite was only read for Zenodo records and without `?affiliation=true`,
  so the ROR affiliations repositories register (UL Research Institutes, ror.org/045n75910, for
  every ULRI poster) never reached the records. `backfill_datacite_ror_affiliations.py` fetches
  DataCite with affiliations (cached, parallel, under the rate limit) and, for each matching
  creator, adds the ROR affiliation named by the ROR display name, or puts the id on an
  affiliation with exactly that name. The id comes from the repository, so it is used as given.
  Delivered 2026-10-23: 15,377 ROR affiliations added or identified in 5,914 records (6,860
  pre-2025, 8,517 in 2025). Both backfills were checked idempotent and synced to
  `poster_index_19860101-20241231/merged` and `poster_index_20250101-20251231/merged`.

## [0.39.12] - 2026-10-02

### Added
- **A record with no DOI takes the DOI of its own published abstract.** Institutional Figshare posters
  often carry only a Handle. Some were also published as a meeting abstract or short paper and list
  that DOI among their related identifiers (Sussex posters 23431121 to 23431460, BMC Neuroscience
  abstracts; Sussex 23428856, a CHI paper). New `adjacent_doi` module: for a record without a DOI, the
  first related DOI whose registered title matches the poster's title (full or before a colon,
  similarity 0.9 or higher, at least 12 characters and two words) becomes its DOI and the relation is
  dropped. A related DOI with a different title is a cited paper and stays a relation.
  `scripts/post_processing/adjacent_doi.py` applies it with a cache of looked-up titles (doi.org
  content negotiation, Crossref and DataCite). Found during the prod migration review, where prod
  showed cited papers' DOIs on 23 Handle-only posters. Across the corpus 186 records have no DOI and
  11 take one, all checked by hand; one of them (Sussex 26371504) gets its own abstract, where prod
  showed the neighbouring abstract in the same supplement.
- **Reviewed non-posters are never delivered.** `src/poster_to_json/excluded_records.csv` lists 14
  Zenodo deposits (6 customer service phone number spam, 8 vendor product sheets) with the reason and
  date. The merge step skips them and `scripts/post_processing/apply_exclusions.py` removes merged
  copies. A platform tombstone does not stop the next harvest bringing them back.

## [0.39.11] - 2026-10-01

### Fixed
- **A record keeps its own DOI when the depositor relates the poster to itself.** The identifier
  cleanup in `align_schema` removed every identifier that also appeared in `relatedIdentifiers`.
  When a depositor listed the poster's own DOI as a related identifier (`IsCitedBy`,
  `IsIdenticalTo`, `References`, ... pointing at itself), the record lost its DOI and kept the
  self-relation: 28 records reached the blob with no DOI (Zenodo 1292418, 2528673, 13364746 and
  others). The first DOI is now the record's own (`own_doi`); relations pointing at it are dropped
  first, and only then are identifiers that leaked in from relations removed.
- **`identifiers` carries only the record's own DOIs.** DOIs read off the poster or copied from the
  depositor's related works stayed in `identifiers` on 11 records (18 DOIs, e.g. Figshare 10279754
  with four). New `repair_identifiers` keeps the first DOI, the deposit DOI and DOIs containing the
  record id (the collapsed legacy family DOIs, so CropTiPS 5483821 is unchanged) and removes the
  rest without turning them into relations. `scripts/post_processing/repair_identifiers.py` applies
  it to an existing corpus, restoring a lost DOI from the raw harvest; older Figshare version files
  get no harvest DOI, since the harvest describes the latest version (idempotent, `--dry-run`).
- **Two Zenodo deposits sharing a borrowed DOI deliver one record.** `find_borrowed_doi_copies`
  dropped a borrowed-DOI Zenodo deposit only when another repository owned the DOI. When the only
  holders are Zenodo deposits, the newest (highest record id) is now kept and the others dropped:
  14837147 (kept 14947868) and 4420001 (kept 7446785), both sharing a ResearchGate DOI.

### Added
- `docs/IDENTIFIER_RULES.md`: what `identifiers` and `relatedIdentifiers` may contain, where each
  rule is enforced, and the 2026-10-01 blob repair. `tests/test_identifier_rules.py`, one case per
  record class from the review.

## [0.39.10] - 2026-09-29

### Changed
- **Every Zenodo record now gets a version, as every Figshare record already does.** Figshare's API
  returns an integer `version` on every record, 1 for a lone poster, and it is copied as is, so all
  9,894 Figshare records carry one. Zenodo keeps the depositor's free-text `version` separate from
  the repository's own number, the record's position in its concept (`relations.version[].index`,
  0-based). 0.39.4 filled `index + 1` only for members of multi-version families, which left 19,790
  lone Zenodo posters (87%) with no version while the equivalent Figshare posters show `1`.
  `convert_zenodo` now fills `index + 1` for every record with a position, lone posters included
  (`1`). A depositor-supplied version is still kept verbatim, and a record with no version graph
  still has none. `scripts/post_processing/backfill_zenodo_version.py` applies this to an existing
  corpus without touching depositor versions (idempotent).

## [0.39.9] - 2026-09-29

### Fixed
- **References with an identifier now reach the platform.** posters.science shows a poster's
  references only through `relatedIdentifiers` (Related Resources), and a user sharing a poster adds
  each reference the same way: one identifier, its type inferred, relation `References`. Our reference
  lists are free text, so most never became relations: the converter never read Zenodo's own
  `metadata.references`, and the references poster2json parsed off the poster were only linked when
  their DOI was also scraped as an identifier. Poster 2979 (Zenodo 10801927) showed one reference while
  Zenodo lists three. New `reference_links` module: one identifier is read from each citation in the
  order the platform's share form infers types (a DOI wins, even inside a doi.org URL; then arXiv,
  PMID, then any other URL; trailing punctuation and unbalanced brackets trimmed, balanced brackets in
  a DOI kept) and appended as a `References` relation, deduplicated against existing relations and the
  record's own identifiers. `convert_zenodo` applies it to the deposit's reference list, and the merge
  pipeline applies it to the poster-parsed `references` (`link_poster_references`, a default step).
  Citations without any identifier stay as text; DataCite relations require an identifier, and the
  share form cannot add them either. `scripts/post_processing/backfill_reference_links.py` applies the
  same rule to an existing corpus (idempotent).
- **The merger no longer drops repository relations.** `relatedIdentifiers` had no merge rule, so when
  the extraction carried any relations of its own, the depositor's related works and references were
  replaced wholesale. It is now a union: repository relations first, then any extra the extraction
  adds, deduplicated (doi.org prefix and case ignored).

## [0.39.8] - 2026-09-24

### Fixed
- **A Zenodo deposit that borrowed the DOI of a record we also hold is dropped as a copy.** Zenodo
  lets a depositor register an existing DOI instead of minting one, so a Zenodo record can carry a
  Figshare, ResearchGate or journal DOI. When that DOI is carried as its own identifier by a record
  from another repository in the corpus, the Zenodo deposit is the same poster deposited twice. The
  copy used to ship as a DOI-less duplicate (general cleanup had already removed the borrowed DOI,
  since the depositor also listed it as a reference), and the platform showed it as a second search
  result or, when matched by its original DOI, in place of the real version. `link_versions.py` now
  collects borrowed-DOI Zenodo deposits from the raw harvest (`is_borrowed_doi`), picks the ones
  whose DOI another repository's record owns (`find_borrowed_doi_copies`), removes them before
  linking and deletes their files. A borrowed DOI that nothing else in the corpus carries (a
  journal or ResearchGate DOI, typically) is left alone. On the current corpus this drops 12 of the
  544 borrowed-DOI Zenodo deposits, each confirmed to carry the same title as the record that owns
  its DOI: 2 had already lost the borrowed DOI and shipped DOI-less (1196536, copy of Figshare
  5467180 v3; 1196563, copy of Figshare 5959984 v1), and 10 still carried it, so two delivered files
  claimed one DOI.

## [0.39.7] - 2026-09-24

### Fixed
- **Control characters are removed from titles by default** (`strip_title_control_chars`, a new
  default step of the merge pipeline, after `strip_title_html`). A few deposit titles carry a C0
  control character, typically a vertical tab where a line break was pasted (3 of 32,674 corpus
  records). Renderers drop it silently and glue two words together (the platform shows
  "Crocodyliformesupon"). Each control character is now replaced with a space, keeping the word
  boundary. Accented and other non-ASCII text is untouched. Applies to records produced from now
  on; the frozen blob is unchanged until the next re-push.

## [0.39.6] - 2026-09-18

### Changed
- **The bare numeric repository id is no longer emitted as an `identifierType: "Other"`
  identifier.** Every Zenodo and Figshare record was carrying its numeric record/article id as a
  second identifier typed `Other` (about 22,780 Zenodo and 9,894 Figshare records). It is not a
  resolvable identifier on its own, DataCite has no type for it (hence `Other`), and it is
  redundant with the DOI, which already embeds it (`10.5281/zenodo.<id>`, `10.NNNNN/<id>.vN`). The
  auto-indexing field spec lists only the DOI, so `convert_zenodo` and `convert_figshare` now emit
  the DOI (and, for institutional Figshare with no DOI, the Handle) and drop the numeric `Other`.
  Downstream consumers that need the raw id can take it from the DOI. Affects records produced
  from now on; the frozen blob is unchanged until the next re-push.

## [0.39.5] - 2026-09-17

### Added
- **`collapse_shared_doi_families`: legacy Figshare families that collide on a DOI collapse to
  one record.** A DOI is a unique identifier, so two poster records must not carry the same one.
  Some legacy ANDS-minted Figshare articles (10.4225 / 10.25909 style) registered a single DOI
  across every version, so their harvested versions collide on it. Those versions are the same
  underlying poster, so the family now collapses to its latest version; the other DOIs (the
  shared legacy DOI, the concept DOI) are retained on the survivor as additional identifiers so
  old links still resolve. Keys on the DOI collision, never on a specific poster id, so it
  generalises to any such family. `link_versions.py` runs it after `link_families` and drops the
  collapsed duplicates. This prevents corpus regeneration from recreating the duplicate rows a
  downstream migration had to resolve by hand (e.g. Adelaide CropTiPS article 5483821). Zenodo
  is unaffected (concept versions never share a DOI).

## [0.39.4] - 2026-09-16

### Changed
- **Zenodo `version` is filled from the concept sequence for multi-version family members when
  the depositor supplies none.** Zenodo assigns a version by position in the concept (its
  `relations.version[].index`, 0-based). `convert_zenodo` now sets `version = index + 1` when the
  record is part of a multi-version family (index > 0, or index 0 with a newer version present),
  a real repository fact that matches what Zenodo displays and our `versionSequence`. A lone
  single-version poster (index 0 and `is_last`) keeps an empty `version` rather than a noisy "1".
  A depositor-supplied version is kept verbatim, and a record with no version graph keeps an
  absent `version`. Figshare is unaffected (it already carries an integer version). This aligns
  the emitted JSON with the platform's migrated DB, where the same family records were filled.

## [0.39.3] - 2026-09-14

### Fixed
- **Inline HTML is stripped from titles by default** (`strip_title_html`, now a default step of
  the merge pipeline). A title is a plain-text field, but some deposits leave formatting markup
  in it (`<b>`, `<i>`, `<sub>`, ...). The cleaner removes only a fixed set of known inline HTML
  tags, keeping the inner text (`H<sub>2</sub>O` -> `H2O`), and decodes only proper
  semicolon-terminated HTML entities (`&amp;` -> `&`, `&#8722;` -> the minus sign). Two classes
  of content are deliberately preserved: non-HTML angle-bracket content, since a blind `<...>`
  strip would destroy physics notation such as `< Ev >` (an average) and literal placeholder
  words like `<object>`; and a bare `&` used as a literal separator, since a
  non-semicolon-terminated `&reg`/`&amp` must not be decoded (that would turn
  `conserved&regulator` into a trademark symbol). A title is only touched when it carries a
  known tag or a proper entity. Found on 43 corpus records and expected to recur on future
  harvests, hence the default fix.

## [0.39.2] - 2026-09-14

### Fixed
- **The posters.science auto-registration stamp is now stripped from `version` by default.**
  A number of merged records carried `version: "Posters.science automated"`, which is not a
  repository version: verified against both the live Zenodo API and the raw harvested metadata
  on disk, the deposit's own `version` is empty for these records, so the string was injected by
  the platform's auto-registration, not supplied by the repository. `normalize_version` (already
  a default step of the merge pipeline) now recognizes the stamp via `_VERSION_PLATFORM_STAMP_RE`
  and drops it, alongside the existing URL / over-long / spam rules. Real version designators
  (`1.0`, `v2`, `2019-03`, dotted numerics) are unaffected. Any run of the pipeline now produces
  a clean `version` field. A one-off re-derivation of the existing corpus (restoring `version`
  from the raw deposit) cleared the stamp from 4,982 records and left the ~11k legitimate
  repository versions untouched.

## [0.39.1] - 2026-09-09

### Fixed
- **Figshare articles that share one article-level DOI across versions are now linked, not
  collapsed.** Older ANDS-minted deposits (10.4225 style) carry a single DOI for every version,
  with no per-version `.vN`. Version linking keyed siblings by DOI, so those versions collapsed
  into one and got no relations (observed on Adelaide article 5483821, its only occurrence in
  the corpus). `VersionFamily` now carries a version-distinct `version_id`: the DOI where a
  per-version DOI exists, otherwise the version-specific Figshare URL (`url_public_html`). For
  the shared-DOI case the article DOI becomes the family root (it resolves to the latest, like
  a Zenodo concept DOI), the sibling chain uses the version URLs typed `URL`, and the
  self-referential `IsVersionOf` at the shared DOI is suppressed. `link_versions.py` likewise
  disambiguates a shared DOI in its raw index by the record's version number. No behavior change
  for Zenodo or for Figshare with per-version `.vN` DOIs.

## [0.39.0] - 2026-09-03

### Added
- **Version linking for auto-indexed posters** (`src/poster_to_json/version_linking.py`).
  Auto-indexing harvests each repository version as its own record, so a poster deposited
  twice as v1 and v2 appeared in the corpus as two unrelated posters. Every version is still
  kept; they are now identified as a family and linked, so the platform can populate the
  versioning model added in posters-science PR #49 (`versionRootId` / `versionSequence` /
  `isLatestVersion`).

  **Only fields the poster schema already defines are written.** No new fields, no schema
  change. Each record in a family gets `relatedIdentifiers` entries using the DataCite version
  relations: `IsVersionOf` pointing at the family's DOI, and `IsNewVersionOf` /
  `IsPreviousVersionOf` pointing at the harvested siblings. The platform reads its three
  columns straight off those: the root from the `IsVersionOf` target, `isLatestVersion` from
  the absence of an `IsPreviousVersionOf`, and the sequence from position in the chain.

  The family anchor is a real resolvable DOI in both repositories. Zenodo publishes it as the
  concept DOI; Figshare has no concept DOI, but the article DOI with the `.vN` suffix removed
  is registered with DataCite and resolves to the latest version, so it serves the same role.
  The 23 records with neither are grouped by an internal repository-scoped key that is never
  written to a poster.

  `version` is never touched. It is the depositor's own statement, Zenodo lets them put
  anything in it (dates are common, and one corpus record reads "Posters.science automated"),
  and it cannot carry ordering. Cleaning up junk version strings is a field-normalization job.

  Sequence comes from the repository, never from local ordering. Zenodo's
  `relations.version[].index` counts the whole family and our harvest has gaps: concept
  10572542 gives us index 1 and index 2 while index 0 was never indexed. The sequence orders
  siblings and detects stale flags; it is not published.

  A repository's latest-flag is only true as of harvest time, and our stored metadata is a
  snapshot. A record harvested while it was newest keeps claiming to be latest, so holding a
  higher sequence in the same family is treated as proof the flag went stale. This corrected
  16 flags.

  One version can be more than one file, when a poster was re-ingested in a later harvest
  batch under the same DOI. Those files are the same version, not siblings: they collapse to
  one slot for ordering and neighbour links, and every file is still annotated.

  Records that are the only known version of their family, at sequence 1 with nothing newer
  upstream, are left byte-identical.

  Depositor-declared version relations are preserved. Only relations pointing at a DOI in the
  record's own computed family are rewritten, that being the exact set we emit. An earlier
  draft stripped every version relation before rewriting, which destroyed 25 depositor-declared
  ones (record 12681959 arrived with its own `IsVersionOf`). Verified against the pre-run
  backup: 2,219 records changed, 0 lost a relation.

- **`scripts/post_processing/link_versions.py`** links families across an existing corpus,
  which per-record conversion cannot do because it sees one deposit at a time. `--raw` is
  required (the version graph exists only in the raw harvest) and accepts a directory of
  per-record JSON as well as ndjson. Supports `--dry-run`, `--out` and `--report`, and is
  idempotent.

  `--corpus` is repeatable and every slice that could share a family must be in one run. This
  is not a convenience: all 16 multi-version families on the corpus span the pre2025 and
  data2025 harvest batches, because a poster deposited in one year and revised in a later one
  has its versions in different batches by construction. Linking the batches separately finds
  nothing.

### Changed
- **`version` is a deposit-only field in the merger.** Which version of a deposit a poster is
  is something only the repository knows; a version string read off the poster face is
  unrelated, so extraction can no longer contribute it.

### Corpus run (2026-09-03)

Run against `/storage/poster-work/{pre2025,data2025}/merged` on hpcf, 31,363 posters against
39,471 raw harvested records:

```
records with a version signal  : 31,147   (216 without)
distinct families              : 31,119
families with >1 version held  :      16   (32 records, all spanning both batches)
lone later versions            :   2,210   (we hold v2+, earlier versions never harvested)
stale latest flags corrected   :      16
duplicate files collapsed      :      12
records with no family DOI     :      23
files written                  :   2,219
```

Verified idempotent on a second pass (0 files written) and spot-checked against the live
Zenodo API.

### Notes
- An earlier draft of this feature wrote a `versionInfo` object holding `versionRoot`,
  `versionSequence`, `isLatestVersion`, `versionCount` and `versionSource`. It was dropped
  before release. `versionInfo` is not in the poster schema, and measuring it against the
  corpus showed it was almost entirely redundant: `versionRoot` is the `IsVersionOf` target,
  and `isLatestVersion` is derivable from the absence of an `IsPreviousVersionOf` on all
  annotated records with zero counterexamples. The stated justification for the object,
  that relations cannot express "not the latest" when the newer sibling was never harvested,
  turned out not to occur in the data. Only `versionSequence` is genuinely unexpressible, and
  the platform can number a chain itself. Trade-off: a lone upstream-v3 ingests as sequence 1
  and needs renumbering if a later harvest fills the gap.

- Scope is repository-declared version families only. Posters deposited twice under separate
  DOIs, and posters cross-posted to both Zenodo and Figshare, are duplicates rather than
  versions and are not touched here. That population is larger (822 groups covering 1,764
  records) and cannot be resolved without judgement: the largest group is fourteen different
  Loughborough posters sharing a conference series title. See
  `docs/DUPLICATE_LINKING_PROPOSAL.md` for the evidence tiers and the open questions, which
  need a team decision before anything is built.

## [0.38.1] - 2026-07-14

### Fixed
- **`restore_blocked_content` re-conforms the schema after re-attaching.** The re-attached
  `researchField` is raw extraction, so restored records now run `align_schema` to lift it to
  an OpenAlex domain and re-mirror `domain` (previously left non-conformant / mirror-stale).

## [0.38.0] - 2026-07-14

### Changed
- **License enforcement is now a default step of the pipeline.** `MetadataMerger.merge`
  classifies each record and strips poster-derived content (sets `_license_blocked`) for any
  non-open license (blocked or unknown/unlisted -> default-deny), via `enforce_license`. No
  poster leaves the merge with content it is not licensed to redistribute. License logic
  moved to `src/poster_to_json/license_policy.py` (single source of truth; the
  scripts/post_processing shim re-exports it). Disable with `MetadataMerger.ENFORCE_LICENSE = False`.

## [0.37.5] - 2026-07-14

### Added
- **`correct_export.py`**: produces a license-compliant version of a platform DB ndjson
  export -- recovers dropped `rightsList` from our corpus (by the record's own Zenodo/
  Figshare id), reclassifies with the normalized policy, and strips content + blanks the
  thumbnail for non-open licenses via `strip_extracted_content`.

## [0.37.4] - 2026-07-14

### Fixed
- **License classifier normalizes format variants** (`license_policy.classify_license`):
  license strings are now folded fair-ly-style (strip case/spacing/punctuation) and
  resolved through an alias map before whitelist/blocklist matching, so `CC BY 4.0`,
  `CC0`, `cc-by`, `Apache 2.0`, `cc-by-3.0-us` classify correctly instead of falling to
  `unknown`/blocked. Prevents wrongly stripping ~6k open posters.

## [0.37.3] - 2026-07-14

### Added
- **Universal exact-collapse pass** (`collapse_exact.py`): merges field values that are
  identical after aggressive normalization (strip diacritics, casing, and all whitespace /
  punctuation down to alphanumerics), catching stray-formatting duplicates -- double / non-
  breaking / zero-width spaces, casing, hyphenation (`Lyon,  France`, `PolitecnicodiTorino`,
  `DigitalHumanities`). Deterministic and conservative: only byte-identical alphanumeric
  content merges, so distinct entities (UC San Diego vs UC Berkeley) are never collapsed.
  Runs for publisher / funder / affiliation / subject / location.

### Fixed
- **UC department-level cross-campus mis-merges** (`fix_uc_crosscampus.py`): 3 long
  "Department of X, University of California, <campus>" strings had merged across campuses
  (department name dominated the embedding; no ROR to split on). Restored from the pre-merge
  snapshot (4 records). Clean campus names were unaffected.

## [0.37.2] - 2026-07-11

### Added
- **Conservative subject surface-merge** (`build_subject_surface_map.py`): folds only
  surface variants (case, hyphen/punctuation, light plural stem) so `machine learning`
  / `Machine Learning` / `machine-learning` collapse, while ANZSRC controlled-vocabulary
  labels ("... not elsewhere classified") and distinct concepts are preserved. Unicode-safe
  (non-Latin scripts are not stripped to an empty key).
- **`build_synlustre.py --min-freq`**: only cluster terms at/above a frequency, making very
  large fields (subjects, ~97K terms) tractable at full dimension without PCA.

### Fixed
- **Conference-location geocoding excludes virtual locations.** `conference_location_geocode.py`
  no longer geocodes pure-virtual strings ("Online", "Virtual", "on-line", "Remote", ...),
  which Nominatim fuzzy-matched to real cities (Online -> Montpellier, Virtual -> Moscow).
  Strings that also name a city ("Berlin / online") are unaffected.

## [0.37.1] - 2026-07-10

### Fixed
- **`researchField` / `domain` schema conformance.** `poster_schema.json` requires
  `researchField` to be one of the four OpenAlex top-level domains (Health / Life /
  Physical / Social Sciences). `align_schema` now lifts field-level and
  foreign-language values (Computer Science, Arts and Humanities, Geowissenschaften,
  …) up to their parent domain and omits unmappable ones, then mirrors the result to
  `domain` (the key the auto-index ingestion reads). `scripts/post_processing/
  fix_research_field_domain.py` backfills this into an already-built corpus (1,085
  records corrected in the delivered set).

## [0.37.0] - 2026-07-10

### Added
- **Acronym / short-token holdout in synonym clustering.** Acronyms and short
  (`< 4` char) tokens are held out of the HDBSCAN clustering that collapses
  `publisher` / `funder` / `affiliation` / `subject` variants, so they no longer
  act as spurious join keys (e.g. `ZHAW → Z`, `LUH → HU`) and unrelated field
  values sharing a short string are no longer merged.
- **ROR-based cluster splitting for institution fields.** A synonym cluster that
  spans two or more distinct ROR ids is partitioned back into per-ROR
  sub-clusters before a canonical is chosen, so lexically-close but distinct
  institutions (e.g. *University of Washington* vs *Washington University*) are
  not collapsed together.
- **Geocoding-based conference-location normalization.** Conference locations are
  normalized by geocoding (Nominatim) and grouping on `(country, city)`, yielding
  canonical `"City, Country"` names and keeping genuinely different places apart
  instead of merging free-text variants.
- **2025 publisher backfill + rigor cleaning.** Missing 2025 publishers are
  sourced (Figshare custom field, else a local LLM from poster content), then run
  through a deterministic rigor pass that drops hedge phrases, author citations,
  bare-generic and placeholder junk to the repository fallback.
- **V-measure validation harness.** Added `validate_vmeasure.py`, which scores
  `publisher` / `funder` / `affiliation` / `subject` synonym-clustering quality
  against a gold set with the V-measure metric across an epsilon sweep, to guard
  against over-merge regressions and tune `cluster_selection_epsilon` per field.

### Fixed
- **Single-character and string-shaped affiliations.** Single-character junk
  affiliations are dropped, and bare-string affiliations are coerced to proper
  list-of-object form so the list-guarded normalizers no longer skip them.
- **Short-acronym affiliation mis-merges.** Affiliations previously collapsed onto
  a wrong short canonical are restored from the pre-merge snapshot.

[0.37.0]: https://github.com/FAIRDataIHub/poster-repo-to-json/releases/tag/v0.37.0
