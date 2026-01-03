"""
Management command to seed test data for package system
Run: python manage.py seed_test_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.package.models import Package, PackageCategory, PackageFreelancerProfession, PackageRequirement
from apps.freelancer.models import FreelancerProfession
from apps.user.models import Profile, Profession, ProfileProfession

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed test data for package system'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Starting to seed test data...'))
        
        # 1. Create professions in both models
        self.stdout.write('Creating professions...')
        
        # FreelancerProfession (for packages)
        smm_freelancer_prof, _ = FreelancerProfession.objects.get_or_create(
            name="SMM Mütəxəssisi",
            defaults={'description': 'Sosial media marketinq mütəxəssisi'}
        )
        design_freelancer_prof, _ = FreelancerProfession.objects.get_or_create(
            name="Qrafik Dizayner",
            defaults={'description': 'Qrafik dizayn mütəxəssisi'}
        )
        
        # Profession (for user profiles)
        smm_prof, _ = Profession.objects.get_or_create(name="SMM Mütəxəssisi")
        design_prof, _ = Profession.objects.get_or_create(name="Qrafik Dizayner")
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Created professions'))
        
        # 2. Create test users with profiles
        self.stdout.write('Creating test users...')
        
        users_data = [
            {
                'email': 'ali@test.com',
                'first_name': 'Əli',
                'last_name': 'Məmmədov',
                'profession': smm_prof,
                'rating': 5
            },
            {
                'email': 'leyla@test.com',
                'first_name': 'Leyla',
                'last_name': 'Həsənova',
                'profession': smm_prof,
                'rating': 4
            },
            {
                'email': 'vugar@test.com',
                'first_name': 'Vüqar',
                'last_name': 'Əliyev',
                'profession': design_prof,
                'rating': 5
            },
            {
                'email': 'aysel@test.com',
                'first_name': 'Aysel',
                'last_name': 'Quliyeva',
                'profession': design_prof,
                'rating': 4
            },
        ]
        
        created_users = []
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                }
            )
            
            if created:
                user.set_password('test123')
                user.save()
            
            # Create or update profile
            profile, _ = Profile.objects.get_or_create(
                user=user,
                defaults={
                    'is_freelancer': True,
                    'rating': user_data['rating'],
                    'description': f'Professional {user_data["profession"].name}'
                }
            )
            
            # Update profile if exists
            if not created:
                profile.is_freelancer = True
                profile.rating = user_data['rating']
                profile.save()
            
            # Add profession to profile
            ProfileProfession.objects.get_or_create(
                profile=profile,
                profession=user_data['profession'],
                defaults={'is_main': True}
            )
            
            created_users.append(user)
            self.stdout.write(f'  ✓ Created/Updated user: {user.email}')
        
        # 3. Create package categories
        self.stdout.write('Creating package categories...')
        categories_data = [
            "Marketinq",
            "Dizayn",
            "Proqramlaşdırma",
            "Məzmun Yaradıcılığı",
            "Video Montaj"
        ]
        
        categories = []
        for cat_name in categories_data:
            cat, _ = PackageCategory.objects.get_or_create(name=cat_name)
            categories.append(cat)
            self.stdout.write(f'  ✓ Created category: {cat.name}')
        
        category = categories[0]  # Use first category for package
        
        # 4. Create test package
        self.stdout.write('Creating test package...')
        package, created = Package.objects.get_or_create(
            slug="smm-paket",
            defaults={
                'name': 'SMM Paket',
                'description': '<p>Professional sosial media marketinq xidməti. Instagram, Facebook və digər platformalar üçün.</p>',
                'price': 500,
                'period': 30,
                'category': category
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'  ✓ Created package: {package.name}'))
        else:
            self.stdout.write(f'  ℹ Package already exists: {package.name}')
        
        # 5. Add professions to package
        self.stdout.write('Adding professions to package...')
        
        PackageFreelancerProfession.objects.get_or_create(
            package=package,
            freelancer_profession=smm_freelancer_prof,
            defaults={'price': 300}
        )
        
        PackageFreelancerProfession.objects.get_or_create(
            package=package,
            freelancer_profession=design_freelancer_prof,
            defaults={'price': 250}
        )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Added professions to package'))
        
        # 6. Add requirements to package
        self.stdout.write('Adding requirements to package...')
        
        requirements_data = [
            "Aylıq 30 post",
            "Story dizaynı",
            "Hashtag tədqiqatı",
            "Analitika hesabatı",
            "Rəqib analizi",
            "Məzmun planlaması"
        ]
        
        for req_text in requirements_data:
            PackageRequirement.objects.get_or_create(
                package=package,
                requirement=req_text
            )
        
        self.stdout.write(self.style.SUCCESS(f'  ✓ Added {len(requirements_data)} requirements'))
        
        # 7. Summary
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('SEED COMPLETE!'))
        self.stdout.write('='*60)
        self.stdout.write(f'Total Users: {User.objects.count()}')
        self.stdout.write(f'Total Freelancers: {Profile.objects.filter(is_freelancer=True).count()}')
        self.stdout.write(f'Total Packages: {Package.objects.count()}')
        self.stdout.write(f'Total Categories: {PackageCategory.objects.count()}')
        self.stdout.write(f'Total Professions: {Profession.objects.count()}')
        self.stdout.write(f'Total Requirements: {PackageRequirement.objects.count()}')
        self.stdout.write('\nTest the API:')
        self.stdout.write('  # Normal search')
        self.stdout.write('  curl -X POST http://localhost:8000/api/packages/search/ \\')
        self.stdout.write('    -H "Content-Type: application/json" \\')
        self.stdout.write('    -d \'{"query": "SMM"}\'')
        self.stdout.write('\n  # AI suggestions (no results)')
        self.stdout.write('  curl -X POST http://localhost:8000/api/packages/search/ \\')
        self.stdout.write('    -H "Content-Type: application/json" \\')
        self.stdout.write('    -d \'{"query": "xyz123nonexistent"}\'')
        self.stdout.write('\n')
