# Test plan
1. Open the home page and confirm role options are displayed.
2. Upload a valid text-based PDF. Confirm a results page appears.
3. Upload a valid DOCX. Confirm a results page appears.
4. Select Supply Chain Analyst and confirm role keywords are checked.
5. Confirm score values are between 0 and 100.
6. Open History and confirm the analysis is recorded.
7. Upload a .txt file and confirm a helpful validation message appears.
8. Test an empty upload and an oversized file.
9. Test an image-only/scanned PDF and confirm the limitation is explained.
10. Verify mobile layout in a phone-sized browser.

# Expected result
Valid PDF/DOCX files with extractable text produce a resume score, ATS-style keyword percentage, section checks, missing keywords and suggestions. Unsupported or unreadable files produce an error message rather than a server crash.

## Automated tests
Run `python -m unittest discover -s tests -v` from the project folder.
