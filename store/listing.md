# Store listing (draft)

App name is still **Form**, a working name. Change it everywhere once the final name is chosen (feature 30).

## Basics
- **Category:** Health & Fitness
- **Price:** Free
- **Age rating:** 12+ on Apple (people can share photos and comments with friends); "Teen" or "Everyone" on Google after the rating questionnaire
- **App ID:** `com.peterdelafuente.form` (can't be changed after the first upload; change it before then if the name changes)
- **Support page:** https://minimatt121.github.io/form-workout-tracker/support.html
- **Privacy policy:** https://minimatt121.github.io/form-workout-tracker/privacy.html

## Apple
- **Subtitle (30 max):** Workout log for you and friends
- **Promotional text (170 max):** Log your training in seconds, build routines, and keep each other going with crews, duels and friendly nudges. No strangers, no influencers: just your people.
- **Keywords (100 max):** gym,workout,log,tracker,lifting,weights,routine,friends,streak,fitness,strength,progress

## Google Play
- **Short description (80 max):** Log workouts in seconds and train together with your friends.

## Full description (both stores)
Form is a simple workout log with a social side made only for the people you actually train with.

LOG IN SECONDS
• Strength, cardio, flexibility or anything else
• Routines like "Push day" fill in last time's numbers for you
• Rest timer, kg or lb, and 8 colour themes

SEE YOUR PROGRESS
• Personal-best badges the moment you beat a lift
• Charts for every exercise, with your heaviest lift and estimated max
• Day streaks, weekly totals, and private body tracking with before-and-after photos

TRAIN WITH FRIENDS
• Friends only. Nobody else sees your posts
• Share workouts with photos and short videos, and tag who trained with you
• React with 🔥 💪 🏆 👏 and comment
• Crews: set a weekly goal together and keep a group streak alive
• Duels: challenge a friend to the most workouts, weight or minutes
• Spot me: nudge a friend to get to the gym
• See a friend's split, routines and full history (they choose whether to share it)

PRIVATE BY DEFAULT
Your log lives on your phone and syncs to your account only if you sign up. No ads, no tracking, and you can delete your account at any time in Settings.

## Screenshots
`store/screenshots/` holds 6 phone screenshots at 1320 × 2868 (Apple's 6.9-inch size, also accepted by Google Play):
1. Log: streak, today's routine, quick log
2. Routine checklist with last time's numbers
3. Friends: Spot me, duels, crews and the feed
4. Me: profile, totals and chart
5. A friend's profile with their split and history
6. Shareable summary card

## Apple "App Privacy" answers
Data linked to the user, used only for app functionality, not used for tracking:
- **Contact info:** email address (account)
- **User content:** photos or videos, other user content (posts, comments, captions)
- **Health & fitness:** fitness (workouts, when you sign in and sync)
- **Identifiers:** user ID
- **Not collected:** location, contacts, browsing history, purchases, diagnostics, advertising data
- Body tracking photos and measurements stay on the phone and are not collected.

## Google Play "Data safety" answers
- **Collected:** email address, name, user ID, photos and videos, workout and fitness info, in-app messages (comments)
- **Shared with third parties:** none
- **Encrypted in transit:** yes
- **Users can request deletion:** yes, in Settings → Delete my account
- **Purpose:** app functionality and account management only

## Notes for App Review
- Reviewers need a test account with at least one friend and some posts. Create one before submitting (for example `reviewer@…`) and put its login in the review notes.
- Native features to mention: haptics on logging and personal bests, native share sheet for the summary card and invites, Android back button handling. Planned before submission: workout reminder notifications and Apple Health / Health Connect sync (feature 28), which help with Apple's rule against apps that are just a website.

## Before submitting, still needed
1. Final name and app ID (feature 30)
2. Proper email service in Supabase (for example Resend) and **Confirm email** turned back on
3. Developer accounts: Google Play Console (US$25 once) and Apple Developer Program (US$99/year)
4. Android: an upload key for signing, then a closed test with 12 testers for 14 days
5. iPhone: build on a Mac with Xcode or a cloud Mac service, then TestFlight
