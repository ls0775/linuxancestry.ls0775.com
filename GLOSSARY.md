# Linux Ancestry

An interactive genealogy of Linux distributions from 1991 to the present, built from curated DistroWatch records and rendered as timeline and radial family trees.

## Language

**Distribution**:
A Linux operating system entry in the genealogy, with a founding year, optional discontinuation year, and parent relationship.
_Avoid_: OS, project, package

**Family**:
The top-level **Distribution** directly beneath the virtual Linux root from which a branch descends, used to group lanes and assign branch colour.
_Avoid_: Group, cluster, category

**Lineage**:
The full ancestry chain (parents up to the root) and all descendants of a selected **Distribution**.
_Avoid_: Family, branch, path

**Active (in year Y)**:
A **Distribution** founded on or before year Y that has not been discontinued before year Y; without a year qualifier, a **Distribution** with no discontinuation date today.
_Avoid_: Alive, current, maintained

**Discontinued**:
A **Distribution** with a recorded stop date prior to the selected year (or today when viewing the present).
_Avoid_: Dead, defunct, inactive, archived

**Primary Distribution**:
One of the top 50 **Distributions** ranked by DistroWatch's 6-month page-hit table, eligible for fit-all labelling and keyboard tab stops.
_Avoid_: Featured distro, popular distro, major distro

**Curated Field**:
A **Distribution** attribute whose hand-edited value is preserved during scraper merges whenever non-empty (description, parent, start date, name, icon, colour).
_Avoid_: Manual field, static field, override

**Volatile Field**:
A **Distribution** attribute refreshed from freshly scraped data during scraper merges (status, stop date, popularity, desktop, architecture, category, origin, based-on, URL).
_Avoid_: Scraped field, dynamic field, live field
