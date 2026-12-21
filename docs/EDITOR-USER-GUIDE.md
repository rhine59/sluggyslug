# SLUGS website editor user guide

## Sign in

Open [the editor](https://slugs-editor.granvillehouse.synology.me/login) in your browser from any internet-connected computer. Enter the username and password supplied privately by an editor administrator. The editor is separate from the public website, NAS login and GitHub.

The public reorganised archive is at https://slugs.org.uk/new/. Changes saved in the editor appear there immediately. Most contributors should be restricted to the `new` folder.

If your login fails, check the username and password with your administrator. After too many attempts, wait 15 minutes before trying again. Sessions expire after eight hours. Sign out when finished, especially on a shared computer.

## Find your content

The home screen lists files and folders within your permitted folder. Select a folder to browse it, use **Parent folder** to go up and filter the list by filename. Common pages include `index.html` (home), `events.html`, `photos.html`, `newsletters.html` and `history.html`. Blog report pages are under `blog-reports/`.

For each HTML page, **Edit visually** opens the visual builder, **Source** opens the original HTML text, and **History** opens its saved revisions. Other supported text files can be opened in Source. The **Copy link** action provides a public file link. For the current public domain, use `https://slugs.org.uk/` followed by the web-root-relative path if the copied link still uses the old hostname.

## Edit an existing page visually

1. Choose the file and click **Edit visually**.
2. Select text on the displayed page and double-click to edit it. Use the text controls to change formatting or create links.
3. Select a picture to change its image properties. Use **Set image** to select an existing image or upload another.
4. Use the component and style controls to adjust layout when necessary. Preserve the existing navigation and shared site appearance.
5. Click **Save**. Confirm the editor reports **Saved · backup kept**.
6. Open the corresponding page at https://slugs.org.uk/new/ and refresh it. Check formatting, images, links and navigation.

Interactive gallery scripts are disabled inside the editing preview. Test the actual published page to check gallery functionality. Changes are published directly when saved, so check spelling and contact information before saving. Historical email addresses, postal addresses and telephone numbers should remain masked with `###`.

## Edit HTML directly

1. Click **Source** next to the file.
2. Use **Format HTML** to indent and break up long HTML lines. This changes the editing buffer.
3. Make your changes. The source box soft-wraps long lines. **Undo formatting** restores the text from before the last formatting operation, including replacing any subsequent edits after confirmation.
4. Select **Save changes** to publish. Closing the dialog without saving discards its contents.
5. Reload the public page to verify the result.

Formatting can alter whitespace-sensitive layouts. Prefer small targeted changes and use History to recover the previous version if necessary.

## Create pages and upload files

- **New folder** creates a folder at the current location.
- **New page** creates an HTML page with starter content. Enter a filename ending in `.html` or `.htm`, then save it using the source dialog. Reopen it visually to design its content.
- **Upload photos & files** uploads files into the current folder. The limit is 100 MB per file. Supported types include JPEG, PNG, GIF, WebP, AVIF, PDF, Office documents, text, ZIP, audio and video. Use JPEG or PNG for photographs; HEIC and SVG uploads are unsupported.
- The visual builder's image upload limit is 20 MB and uploaded images are placed in an uploads folder beside the page.
- Upload a document before adding a link to it. Use its public URL as the destination. For example, a file called `new/reports/example.pdf` is accessible at `https://slugs.org.uk/new/reports/example.pdf`.
- Replacing an existing file requires confirmation and retains the previous version. Use distinct filenames for new content to prevent accidental replacements.

Uploaded files are public through the website. Check photos and documents for personal information before uploading.

## Undo and recover changes

Open **History** beside a file to see earlier versions, their timestamps and the person who made the change. Choose **Restore this version** and confirm. Restoration also saves a backup of the current version. Check the public page after restoring.

If another person saves the same file while you are editing, the editor rejects the outdated save. Copy any unsaved changes to a private local text file, reopen the latest version and carefully merge your changes. Avoid editing the same page simultaneously.

Revision history covers replacements made through the editor. For recovery from NAS failures or changes made by other tools, the administrator needs separate website and editor data backups.

## Administrator guide — set up an editor account

An existing editor administrator can create accounts from the browser without using the NAS.

1. Sign in at https://slugs-editor.granvillehouse.synology.me/login with an administrator account.
2. Select **User accounts**.
3. Under **Add an account**, enter a unique username of 3–40 characters using letters, numbers, dots, dashes or underscores. Usernames are case-sensitive.
4. Choose a unique initial password of 14–256 characters. Share the password privately using an agreed secure channel.
5. Set **Role** to **Editor** for ordinary contributors.
6. Set **Permitted folder** to `new` to grant editing access to the reorganised site. The folder must exist. A narrower existing path such as `new/blog-reports` limits the account to that folder and its descendants. Leaving it blank grants full access to the mounted website.
7. Click **Create account**. Check that the username, role, permitted folder and active status appear in the list.
8. Send the contributor the editor login URL and their account details privately. Ask them to sign in and confirm they can see the intended folder.
9. Test using a disposable page in that folder. Have the user edit and save it and verify the published page. Confirm restricted users cannot browse parent folders or access account management.

### Roles and access

| Role | Permissions |
| --- | --- |
| Editor | Browse, edit, create, upload, and restore content within the permitted folder |
| Administrator | Manage editor accounts, inspect recent activity and edit content within the account's file scope |

Use the Administrator role only for trusted site maintainers. Administrators can change other accounts' access, so this role grants broader administrative authority. Keep a second trusted administrator for account recovery.

### Edit, reset or revoke an account

Select **User accounts**, then **Edit account** next to the username. Change the role or permitted folder, or enter a new password to reset it. Leave the password field blank to retain the current password. Select **Update account**. Use **Disable** to revoke access and **Enable** to reinstate an account.

Changing an account's settings or disabling it invalidates existing sessions. The editor requires a different administrator to change the signed-in administrator's own account. The interface provides password resets through administrators; it has no email-based self-service reset. Share any replacement password privately. Select **Activity** to inspect recent login, editing and account events.

## First installation administrator setup

The production editor already has an administrator. The following procedure applies to a fresh installation with an empty private data volume.

On the NAS, after deploying the editor and configuring HTTPS, retrieve the private setup code:

```sh
sudo docker exec slugs-editor cat /data/setup-token
```

Open https://slugs-editor.granvillehouse.synology.me/setup, enter the code and create the first administrator username and password. Use a password of at least 14 characters. Sign in through the normal login page. The setup endpoint returns 404 once an account exists. If you receive 404 on the live installation, use an existing administrator account.

## Publishing the editor on the internet

The deployment runs on the Synology NAS with Docker container `slugs-editor`. The public HTTPS address is https://slugs-editor.granvillehouse.synology.me/. DNS points to the NAS internet connection and the router forwards public HTTPS traffic to NAS port 443. The Synology reverse proxy routes requests to the local editor.

| Setting | Value |
| --- | --- |
| Public source | HTTPS, slugs-editor.granvillehouse.synology.me, port 443 |
| Reverse proxy destination | HTTP, 127.0.0.1, port 8097 |
| Container port | 8080 |
| Site mount | /volume1/web/slugs:/site:rw |
| Persistent account/history volume | slugs-editor-data:/data |
| Forwarded protocol header | X-Forwarded-Proto: https |
| Forwarded hostname header | X-Forwarded-Host: slugs-editor.granvillehouse.synology.me |

Assign a trusted certificate for the editor hostname in DSM Security → Certificate → Settings. Keep `COOKIE_SECURE=1`, `TRUST_PROXY=1` and the internal loopback binding. Keep the original proxy configuration and existing website portals when rebuilding.

Detailed administrator procedures are in [Deployment](DEPLOYMENT.md), [Rebuild, setup and test](REBUILD-SETUP-TEST.md) and [Security and recovery](SECURITY.md).

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Login page fails to open | Check the address, internet connectivity, NAS service and certificate assignment |
| Incorrect username/password | Ask the administrator to check whether the account is enabled or reset its password |
| Unable to browse outside a folder | Ask the administrator to confirm the permitted folder |
| Save fails due to a conflict | Reopen the current file and merge your changes |
| Origin mismatch | Check HTTPS forwarded headers and the deployed Waitress proxy fix with the NAS administrator |
| Upload rejected | Check file type, file size and folder permissions |
| Public page looks unchanged | Reload with Command-Shift-R on Mac or Ctrl-Shift-R on Windows, and verify the exact published path |
| Accidentally changed a page | Use History to restore an earlier version |

## Verified public deployment

A live HTTPS check on 21 December 2026 confirmed the editor hostname resolved, the sign-in endpoint returned HTTP 200, the health endpoint returned HTTP 200 and `{"status":"ok"}`, initial setup was closed (404), and unauthenticated file access returned 401. These were read-only checks. Account creation and authenticated editing require an existing administrator login.

Run the included check from a computer with internet access:

```sh
python3 scripts/test-deployment.py
```
