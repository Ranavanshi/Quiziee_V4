# Sources and Verification

## 1. Syllabus and textbook

**Academic session used:** 2026-27 (current session at the time of building this bank). The latest available official BSEB Class 10 syllabus PDF and the current Bihar State Textbook Publishing Corporation (BSTBPC) Class 10 textbook listing were checked.

**Official BSEB Class 10 syllabus PDF:**  
http://biharboardonline.com/files/CLASS_10_SYLLABUS%20.pdf

**BSTBPC Class 10 textbook listing:**  
https://bstbpc.bihar.gov.in/Class10.aspx

**Prescribed textbook content used for chapter names and concepts:**  
A public copy of the BSEB Class 10 Economics textbook (`हमारी अर्थव्यवस्था / Our Economy`, Part 2) was checked at:  
https://cdn1.byjus.com/wp-content/uploads/2020/02/Bihar-Board-Class-10-Economics-Textbook-in-Hindi.pdf

The BSTBPC page lists Class 10 Economics as `Our Economy` (English) and `Arthvyavastha` / `Hamari Arthvyavastha` (Hindi). The direct book-page fetch for the English title did not render a usable chapter list during this run, so the chapter list was cross-checked against the textbook content and the actual BSEB Social Science papers.

### Verified chapter list (7 chapters)

| No. | Hindi chapter name | English chapter name |
|---:|---|---|
| 1 | अर्थव्यवस्था एवं इसके विकास का इतिहास | Economy and History of Its Development |
| 2 | राज्य एवं राष्ट्र की आय | State and National Income |
| 3 | मुद्रा, बचत एवं साख | Money, Savings and Credit |
| 4 | हमारी वित्तीय संस्थाएँ | Our Financial Institutions |
| 5 | रोजगार एवं सेवाएँ | Employment and Services |
| 6 | वैश्वीकरण | Globalisation |
| 7 | उपभोक्ता जागरण एवं संरक्षण | Consumer Awareness and Protection |

**Why this list, and not the 5-chapter NCERT list?**  
The actual BSEB Class 10 Social Science (Compulsory) papers from 2022-2026 contain Economics questions on state income, financial institutions, employment/services and consumer protection that match the 7-chapter BSEB state textbook. The 5-chapter NCERT `Understanding Economic Development` list (Development; Sectors; Money and Credit; Globalisation; Consumer Rights) does not match those papers. The 7-chapter list is therefore used.

**Official unit weightage:**  
The Social Science syllabus/blueprint gives **17 marks** to `Our Economy` (Economics) out of 80 theory marks. No official chapter-wise marks split was found; the bank's chapter allocation is explained in `CHAPTER_ALLOCATION_REPORT.md` and is not presented as official weightage.

## 2. Previous-year question papers

The following **actual BSEB Secondary School Examination (Annual), Social Science (Compulsory)** papers were read and used for PYQ indexing:

| Year | Subject code | Set | Source |
|---:|---:|---|---|
| 2022 | 111 | Set D | https://biharboardquestionpaper.com/wp-content/uploads/2025/10/bihar-board-class-10-social-science-111-set-d-2022-download.pdf |
| 2024 | 111 | Set A | https://biharboardquestionpaper.com/wp-content/uploads/2025/10/bihar-board-class-10-social-science-111-set-a-2024-download.pdf |
| 2024 | 211 | Set G | https://biharboardquestionpaper.com/wp-content/uploads/2025/10/bihar-board-class-10-social-science-211-set-g-2024.pdf |
| 2025 | 111 | Set E | https://biharboardquestionpaper.com/wp-content/uploads/2025/10/bihar-board-class-10-social-science-111-set-e-2025-download.pdf |
| 2026 | 111 | Set E | https://biharboardquestionpaper.com/wp-content/uploads/2026/02/bihar-board-class-10-social-science-111-set-e-2026.pdf |

These are archival reproductions of original BSEB question papers, not direct downloads from the BSEB server. Each paper identifies the year, examination type, subject code and set code on its cover/header.

**Separation of papers and subjects:**

- All indexed PYQs are from **Social Science (Compulsory)**, subject codes **111/211**.
- The separate optional **Economics (subject code 116)** examination was **not** mixed into this bank.
- **Model papers** were **not** labelled as actual PYQs.
- Different sets of the same year were treated as separate paper sets; repeated/rearranged questions were not counted as independent occurrences.

**Number and years of verified PYQs included:** **53** verified MCQs:

| 2022 | 9 |
| 2024 | 18 |
| 2025 | 14 |
| 2026 | 12 |

**How PYQs are recorded in the bank:**

- `VERIFIED_PYQ_INDEX.json` lists the question ID, year, exam type, subject code, paper set, source URL, chapter, topic and match type.
- `matchType` is `Exact MCQ; options reordered.` The original question and correct option are preserved; wording is lightly standardised for the bilingual format, and option order is changed.
- Correct options were checked against the original question and the prescribed textbook concepts. Unclear or ambiguous questions were excluded rather than labelled as PYQs.

## 3. Years searched but not used for PYQ labels

Papers/links for **2018, 2019, 2020, 2021 and 2023** were searched or located, but their Economics MCQ sections were not fully and reliably readable/verifiable in this run. Examples:

- The 2018 paper was located, but its reading copy was not clear enough to extract and verify the complete Economics MCQ section.
- The 2023 paper file is a scanned copy; the first pages were readable, but the Economics section was not fully machine-readable.
- 2019-2021 paper links were located, but not all could be verified to the required standard within this run.

To follow the rule "never label an unverified question as a PYQ", **no PYQ label in this bank is from 2018-2021 or 2023**. Questions from those years may be represented only as ordinary textbook-style practice questions, not as PYQs.

## 4. Limitations

1. **No official chapter-wise weightage:** only the 17-mark unit weight for Economics was verified. The chapter allocation is an evidence-informed estimate, not official weightage.
2. **Source hosting:** the question papers are from an educational archive, not directly from the BSEB server. Their headers, subject codes and set codes identify them as BSEB Social Science papers.
3. **Consumer court monetary limits:** the bank uses the limits given in the prescribed textbook and the 2025 BSEB paper: District Forum up to Rs 20 lakh, State Commission above Rs 20 lakh up to Rs 1 crore, National Commission above Rs 1 crore. The Consumer Protection Act, 2019 has different monetary limits. Questions on this point state "according to the textbook" to avoid ambiguity.
4. **Changing textbook data:** some textbook data (state income, poverty, per capita income figures) can become dated. The bank avoids unstable current-affairs figures and focuses on stable concepts, definitions, institutions, schemes and dates.
5. **PYQ set coverage:** only five readable paper sets (2022 Set D, 2024 Sets A and G, 2025 Set E, 2026 Set E) were used for the PYQ index. This is not a complete census of all BSEB sets.
