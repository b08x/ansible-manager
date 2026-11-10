# Ansible-Relevant Sources from ISTGrayIAC Source Table

Extracted from *Source Table.pdf*. These are the sources (S46–S57) that specifically cover Ansible.

## Ansible-Specific Sources (S46–S57)

| ID | Type | Content | Lang | Year | PC | NC | NaC | Likes | Venue | Link |
|----|------|---------|------|------|----|----|-----|-------|-------|------|
| S46 | Doc | Best | Ansible | 2019 | - | - | - | - | Ansible | https://docs.ansible.com/ansible/2.8/user_guide/playbooks_best_practices.html |
| S47 | Blog | Bad | Ansible | 2015 | - | - | - | - | GitHub | https://leucos.github.io/ansible-files-layout |
| S48 | Blog | Best/Features | Ansible | 2016 | - | - | - | - | Ansible | https://www.ansible.com/blog/ansible-best-practices-essentials |
| S49 | Blog | Best | Ansible | 2018 | - | - | - | - | New Relic | https://blog.newrelic.com/engineering/ansible-best-practices-guide/ |
| S50 | Slides | Best/Bad | Ansible | 2017 | 0 | 0 | 0 | 4 | SlideShare | https://www.slideshare.net/jtyr/best-practices-for-ansible-roles-development |
| S51 | Blog | Best/Bad | Ansible | 2018 | 2 | 0 | 1 | - | T-Systems | https://blog.t-systems-mms.com/tech-insights/ansible-best-practices |
| S52 | Blog | Best | Ansible | 2018 | 0 | 0 | 0 | - | WordPress | https://mydbops.wordpress.com/2018/04/07/ansible-best-practices/ |
| S53 | Tutorial | Best | Ansible | 2017 | - | - | - | - | GitHub | https://github.com/enginyoyen/ansible-best-practises |
| S54 | Blog | Best/Features | Ansible | 2018 | - | - | - | - | juliosblog | https://juliosblog.com/ansible-and-ansible-tower-best-practices-from-the-field/ |
| S55 | Article | Best | Ansible | 2018 | - | - | - | - | InfinityPP.com | https://www.infinitypp.com/ansible/best-practices/ |
| S56 | Blog | Best | Ansible | 2017 | 1 | 0 | 0 | 0 | OzNetNerd | https://oznetnerd.com/ansible-best-practices/ |
| S57 | Blog | Best | Ansible | 2018 | - | - | - | - | Red Hat | https://www.redhat.com/sysadmin/ansible-best-practices |

## Column Legend

- **PC** = Positive Comments (best practices mentioned)
- **NC** = Negative Comments (bad practices mentioned)
- **NaC** = Neutral Comments
- **Likes** = Social engagement (where available)

## Language-Agnostic Sources Also Relevant to Ansible

| ID | Type | Content | Year | Venue | Relevance |
|----|------|---------|------|-------|-----------|
| S4 | Blog | Def/Feature/Adv | 2016 | ThoughtWorks | General IaC principles |
| S6 | Tutorial | Feature/Adv | 2018 | Hacker Noon | IaC tutorial with Ansible example |
| S7 | Article | Def/Best Features | 2017 | TechBeacon | Best practices |
| S8 | Blog | Def/Features/Challenges | 2018 | CloudBees | Features/challenges |
| S9 | Article | Best | 2018 | DZone | Best practices |
| S13 | Blog | Def/Features/Best | 2018 | Qualibrate | Best practices |
| S14 | Blog | Def/Best/Adv/Features | 2018 | IbexLabs | Best practices with DevOps |
| S17 | Blog | Best/Challenges | 2016 | Puppet | Testing (applies to Ansible) |
| S18 | Blog | Best/Features/Def/Challenges | 2018 | OVO Energy | Complexity management |
| S22 | Blog | Best/Features | 2018 | Thorn Technologies | Best practices |
| S27 | Blog | Best | 2018 | OpenCredo | Self-testing IaC |
| S28 | Slides | Def/Bad/Best | 2015 | SlideShare | Patterns for IaC |
| S30 | Article | Bad | 2018 | DZone | Anti-patterns |
| S31 | Blog | Bad/Best | - | Qualysoft | CI/CD anti-patterns |
| S61 | Article | Best/Bad | 2018 | Medium | Testing practices |

## Filtering Tips

### By Year
```bash
# invoke through the `terminal` tool
python3 -c "
import pymupdf
doc = pymupdf.open('Source Table.pdf')
for page in doc:
    for line in page.get_text().split('\n'):
        if '2018' in line and ('Ansible' in line or 'S4' in line or 'S5' in line):
            print(line)
"
```

### By Source ID Range (Ansible-specific)
```bash
# invoke through the `terminal` tool
python3 -c "
import pymupdf
doc = pymupdf.open('Source Table.pdf')
for page in doc:
    for line in page.get_text().split('\n'):
        for s in ['S46','S47','S48','S49','S50','S51','S52','S53','S54','S55','S56','S57']:
            if line.strip().startswith(f'[{s}]'):
                print(line.strip())
"
```

### Most Cited Ansible Sources (by practice references)

1. **S48** (Ansible.com, 2016) — 8 practice references (naming, variables, Galaxy, vault, quoting)
2. **S50** (SlideShare, 2017) — 7 practice references (naming, Galaxy, testing, vault)
3. **S55** (InfinityPP, 2018) — 6 practice references (naming, variables, Galaxy)
4. **S51** (T-Systems, 2018) — 5 practice references (naming, variables, templates)
5. **S54** (juliosblog, 2018) — 5 practice references (testing, vault, templates)
6. **S57** (Red Hat, 2018) — 4 practice references (idempotence, vault, testing)
7. **S52** (mydbops, 2018) — 4 practice references (naming, Galaxy)
8. **S46** (Ansible Docs, 2019) — 1 practice reference (official best practices)
9. **S49** (New Relic, 2018) — 1 practice reference (idempotence)
10. **S47** (leucos, 2015) — 2 practice references (bad practices, tags)
11. **S53** (enginyoyen, 2017) — 2 practice references (quoting, Galaxy)
12. **S56** (OzNetNerd, 2017) — 1 practice reference

## Accessing Dead Links

Some URLs may be dead (sources from 2015–2019). Use:
- **Wayback Machine**: `https://web.archive.org/web/*/<URL>`
- **Search title** on Google/DuckDuckGo
- **Ansible docs**: Current version at `https://docs.ansible.com/ansible/latest/`

## Source Table Schema

```csv
Study,Type,Content,Lang,Year,PC,NC,NaC,Likes,Venue,Link
[S46],Doc,Best,Ansible,2019,-,-,-,-,Ansible,https://docs.ansible.com/...
```