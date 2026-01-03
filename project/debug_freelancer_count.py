"""
Debug script to check freelancer count issue
Run: python manage.py shell < debug_freelancer_count.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.base')
django.setup()

from django.contrib.auth import get_user_model
from apps.package.models import Package, PackageFreelancerProfession
from apps.user.models import Profile, Profession, ProfileProfession
from django.db.models import Avg

User = get_user_model()

print("\n" + "="*60)
print("DEBUG: Freelancer Count Issue")
print("="*60)

# 1. Check total counts
print("\n1. TOTAL COUNTS:")
print(f"   Total Users: {User.objects.count()}")
print(f"   Total Profiles: {Profile.objects.count()}")
print(f"   Total Freelancers: {Profile.objects.filter(is_freelancer=True).count()}")
print(f"   Total Packages: {Package.objects.count()}")
print(f"   Total Professions: {Profession.objects.count()}")

# 2. Check first package
print("\n2. FIRST PACKAGE INFO:")
package = Package.objects.first()
if package:
    print(f"   Package: {package.name}")
    print(f"   Slug: {package.slug}")
    
    # Check professions for this package
    professions = PackageFreelancerProfession.objects.filter(package=package)
    print(f"   Professions in package: {professions.count()}")
    
    for pfp in professions:
        print(f"\n   Profession: {pfp.freelancer_profession.name}")
        
        # Method 1: Check by profession name
        count1 = User.objects.filter(
            user_profile__is_freelancer=True,
            user_profile__profile_professions__profession__name=pfp.freelancer_profession.name
        ).distinct().count()
        print(f"      Freelancers (is_freelancer=True): {count1}")
        
        # Method 2: All users with this profession
        count2 = User.objects.filter(
            user_profile__profile_professions__profession__name=pfp.freelancer_profession.name
        ).distinct().count()
        print(f"      All users with profession: {count2}")
        
        # Method 3: Check if profession exists in Profession model
        prof_exists = Profession.objects.filter(name=pfp.freelancer_profession.name).exists()
        print(f"      Profession exists in Profession model: {prof_exists}")
        
        if prof_exists:
            prof = Profession.objects.get(name=pfp.freelancer_profession.name)
            count3 = User.objects.filter(
                user_profile__professions=prof
            ).distinct().count()
            print(f"      Users via ManyToMany: {count3}")
            
            # Get average rating
            avg_result = User.objects.filter(
                user_profile__professions=prof,
                user_profile__rating__isnull=False
            ).aggregate(avg_rating=Avg('user_profile__rating'))
            print(f"      Average rating: {avg_result.get('avg_rating')}")
else:
    print("   No packages found!")

# 3. List all professions
print("\n3. ALL PROFESSIONS:")
for prof in Profession.objects.all()[:10]:
    user_count = User.objects.filter(user_profile__professions=prof).distinct().count()
    print(f"   - {prof.name}: {user_count} users")

# 4. List all users with profiles
print("\n4. SAMPLE USERS WITH PROFILES:")
for user in User.objects.filter(user_profile__isnull=False)[:5]:
    profile = user.user_profile
    print(f"   - {user.email}")
    print(f"     Is Freelancer: {profile.is_freelancer}")
    print(f"     Rating: {profile.rating}")
    print(f"     Professions: {profile.professions.count()}")
    for prof in profile.professions.all():
        print(f"       * {prof.name}")

print("\n" + "="*60)
print("DEBUG COMPLETE")
print("="*60 + "\n")
