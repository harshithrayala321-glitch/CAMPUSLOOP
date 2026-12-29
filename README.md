## Campus Loop

**Peer-to-peer academic gear rental and smart campus exchange network built for verified college communities across Greater Hyderabad.**

[![Live Demo](https://img.shields.io/badge/Live_Demo-GitHub_Pages-2ea44f?style=for-the-badge)](https://rayalaharshith.github.io/campus-loop/)
![Network](https://img.shields.io/badge/Network-36_Hyderabad_Colleges-0969da?style=for-the-badge)
![Tech Stack](https://img.shields.io/badge/Tech_Stack-HTML5_%7C_CSS3_%7C_Vanilla_JS-f7df1e?style=for-the-badge)

Campus Loop is a peer-to-peer academic gear rental platform connecting verified students across 36 certified Greater Hyderabad colleges. Rent calculators, lab kits, books, and hardware via campus shuttle routes and smart lockers, backed by institutional email OTP verification, multi-photo listings, and live Wi-Fi offline support.

---

## The Concept Visual

  <source media="(prefers-color-scheme: dark)" srcset="assets/campus-loop-dashboard.png">
  <img src="assets/campus-loop-dashboard.png" alt="Campus Loop Dashboard: 36-college campus network map on the left, active exchange and locker approval on the right.">
</picture>

<sub>The Campus Loop interactive prototype: Multi-college exchange network on the left, verification, handovers, and smart locker control on the right.</sub>

---

## Reviewer Quick-Start (Testing the Prototype)

Because Campus Loop enforces student accountability, **personal email domains (`@gmail.com`, `@yahoo.com`) are blocked at the door.**

1. **Open the live app:** [https://harshithrayala321-glitch.github.io/CAMPUSLOOP/](https://harshithrayala321-glitch.github.io/CAMPUSLOOP/)
2. **Pass the Gate:**
   - Enter any supported Hyderabad institutional email (e.g., `student@vnrvjiet.in` or `test@cbit.ac.in`).
   - Enter any 6-digit OTP (e.g., `582194`).
3. **Explore the Flows:**
   - **Browse & Filter:** Switch between the **36 certified Hyderabad colleges** and toggle item categories (Calculators, Lab Equipment, Textbooks, Components).
   - **Multi-Photo Inspection:** Tap an item to open swipeable card carousels and full-screen modal galleries.
   - **Create a Listing:** Click **+ List Item** to test drag-and-drop image uploads with cover image selection.
   - **Mobile Profile & Milestones:** Check the **Profile** tab to see the 4-milestone trust tracker.
   - **Network States:** Turn off your Wi-Fi or toggle offline in DevTools to watch the live `navigator.onLine` state engine transition to shimmer skeletons and offline handling.

---

## What is Unusual About It

* **Domain-Locked 2-Step Gate:** No anonymous browsing. The app enforces verified institutional emails before any interaction, checking domains across 36 Greater Hyderabad institutions.
* **Campus Shuttle & Locker Integration:** Exchanges aren't random meetups—they coordinate with existing college shuttle stops and campus smart locker bays for asynchronous drop-offs.
* **Zero-Database Offline Resiliency:** Uses native `navigator.onLine` event listeners to transition UI states between shimmer loading skeletons and offline mode when moving through spotty campus network dead zones.
* **Granular Multi-Photo Listing:** Lenders can drag-and-drop multiple images, rearrange them, and pick a custom cover photo right in the client, previewed in swipeable carousels.
* **4-Milestone Progress Tracker:** Encourages students to complete verification, zone binding, and profile setup before high-value equipment (e.g., FPGA boards, Casio fx-991EX) changes hands.

---

## How It Fits Together

```mermaid
flowchart TB
    you["Student Client (Mobile Web)"]

    subgraph gateway["Campus Loop Verification Gate"]
        domainCheck{"Institutional Email Check<br/>(36 Hyderabad Domains)"}
        otpEngine["6-Digit OTP Generator & Matcher"]
    end

    subgraph marketplace["Campus-Scoped Exchange Engine"]
        feed["Marketplace Feed<br/>(Calculators, Lab Kits, Textbooks, Hardware)"]
        search["Zone Discovery<br/>(Home Campus vs. Adjacent Zones)"]
        carousel["Multi-Photo Carousel & Modal Gallery"]
    end

    subgraph logistics["Fulfillment & Handover Logistics"]
        lockers["Smart Locker Stations<br/>(Numbered compartments & secure PINs)"]
        shuttles["College Shuttle Routes<br/>(Handoff route coordination)"]
    end

    subgraph network["Connectivity State Engine"]
        online["Live Wi-Fi Detector<br/>(navigator.onLine)"]
        shimmer["Shimmer Skeletons & Offline UI"]
    end

    you -->|1. Enter Email| domainCheck
    domainCheck -->|If Verified| otpEngine -->|2. Enter OTP| feed
    feed -->|Browse & Filter| search
    feed -->|Inspect Gear| carousel
    feed -->|Reserve Gear| logistics
    you -->|Upload Multi-Photo Listing| feed
    you <-->|Monitor Connectivity| online <--> shimmer
