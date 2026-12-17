# How to add a project to the website

You only need a web browser. No code.

## How the folders work

Projects live in **assets/projects**, sorted by type, then by town:

```
assets/projects/
  bathrooms/
    edison/
    metuchen/
  kitchens/
    south-plainfield/
  basements/
  home-remodels/
  decks/
```

Each type is a tab on the Projects page. Each town folder is one job, shown as a
card; clicking it opens that job's photo gallery. Two jobs in the same town? Name the
second folder `edison-2` (it still shows as "Edison").

## Add a job

1. On GitHub, open **assets/projects**, then the type folder (for example **kitchens**).
2. Click **Add file → Create new file** and type the town, a slash, then `info.txt`,
   for example `edison/info.txt`. In the box below you can write:
   ```
   Kitchen Remodel in Edison
   New cabinets, quartz counters, tile backsplash
   ```
   Line 1 is the title, line 2 a short description. Both are optional (leave the box
   empty and the card just says "Edison"). Click **Commit changes**.
3. You're now in the new town folder. Click **Add file → Upload files** and drag in
   the photos:
   - Name the "before" photo **before.jpg** and the "after" photo **after.jpg** to get
     a before/after pair at the top of the gallery. This is optional.
   - All other photos can keep their normal names. They show in the gallery.
4. Click **Commit changes**.

In about 2 minutes the site updates by itself:

- Every photo gets a web-sized copy, so pages load fast. iPhone .heic photos work too.
- A collage is saved in the **collages** folder (before/after, or a grid of 4 photos),
  with the title and "Apelles Construction", ready for Facebook, Instagram or Google.
- The job appears first in its tab on the Projects page.

## Add a new type

Make a new folder next to the others (for example `additions/edison/info.txt`). It
gets its own tab automatically.

## Change or remove a job

- Fix a title: edit the job's **info.txt**.
- Swap a photo: upload a new file with the same name.
- Remove a job: delete its folder's files (open each one, click the trash icon).

## If something looks wrong

Open the **Actions** tab on GitHub. A red X on "Build project photos" means a photo
could not be read; open it to see which one.
