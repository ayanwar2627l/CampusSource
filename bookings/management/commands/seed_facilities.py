from django.core.management.base import BaseCommand
from bookings.models import Facility


FACILITIES = [
    # ── Computer Labs ──────────────────────────────────────────────
    {
        'name': 'Computer Lab 1',
        'facility_type': 'computer_lab',
        'block': 'Block-1',
        'floor': 'Ground',
        'room_number': '101',
        'capacity': 60,
        'description': 'State-of-the-art computer lab with high-performance workstations, dual monitors, and high-speed internet connectivity. Ideal for programming sessions, software workshops, and project demonstrations.',
        'amenities': 'AC, Projector, 60 Workstations, High-Speed WiFi, Whiteboard, CCTV',
        'booking_advance_days': 7,
    },
    {
        'name': 'Computer Lab 2',
        'facility_type': 'computer_lab',
        'block': 'Block-2',
        'floor': '1st',
        'room_number': '204',
        'capacity': 50,
        'description': 'Well-equipped computer lab suitable for coding competitions, hackathons, and lab sessions. All systems run Linux and Windows dual-boot.',
        'amenities': 'AC, Projector, 50 Workstations, WiFi, Whiteboard',
        'booking_advance_days': 7,
    },
    {
        'name': 'Computer Lab 3',
        'facility_type': 'computer_lab',
        'block': 'Block-3',
        'floor': '2nd',
        'room_number': '301',
        'capacity': 40,
        'description': 'Dedicated lab for data science and machine learning workshops with GPU-enabled workstations.',
        'amenities': 'AC, Smart Board, 40 Workstations, GPU Workstations, High-Speed WiFi',
        'booking_advance_days': 7,
    },

    # ── Mac Labs ───────────────────────────────────────────────────
    {
        'name': 'Mac Lab - Design Studio',
        'facility_type': 'mac_lab',
        'block': 'Block-5',
        'floor': '1st',
        'room_number': '105',
        'capacity': 30,
        'description': 'Premium Mac lab with Apple M-Series iMacs. Perfect for UI/UX design, video editing, iOS development, and creative media projects. Loaded with Adobe Creative Suite and Xcode.',
        'amenities': 'AC, 30 iMacs (M-Series), Adobe Creative Suite, Xcode, Projector, WiFi',
        'booking_advance_days': 10,
    },
    {
        'name': 'Mac Lab - Dev Lab',
        'facility_type': 'mac_lab',
        'block': 'Block-5',
        'floor': '2nd',
        'room_number': '207',
        'capacity': 25,
        'description': 'Mac development lab for iOS and macOS application development. All machines have latest Xcode and developer tools.',
        'amenities': 'AC, 25 MacBook Pros, Xcode, Developer Tools, WiFi, Projector',
        'booking_advance_days': 7,
    },

    # ── Electronics Labs ───────────────────────────────────────────
    {
        'name': 'Electronics & VLSI Lab',
        'facility_type': 'electronics_lab',
        'block': 'Block-4',
        'floor': 'Ground',
        'room_number': 'G-02',
        'capacity': 35,
        'description': 'Advanced electronics lab with VLSI design tools, oscilloscopes, function generators, and PCB fabrication equipment. Suitable for embedded systems, IoT, and circuit design workshops.',
        'amenities': 'AC, Oscilloscopes, Function Generators, VLSI Kits, Soldering Stations, Projector',
        'booking_advance_days': 7,
    },
    {
        'name': 'Embedded Systems Lab',
        'facility_type': 'electronics_lab',
        'block': 'Block-4',
        'floor': '1st',
        'room_number': '110',
        'capacity': 30,
        'description': 'Fully equipped lab for Arduino, Raspberry Pi, ESP32 projects, and robotics workshops.',
        'amenities': 'AC, Arduino Kits, Raspberry Pi, Robotics Kits, 3D Printer, Projector, WiFi',
        'booking_advance_days': 7,
    },

    # ── Seminar Halls ──────────────────────────────────────────────
    {
        'name': 'Seminar Hall A',
        'facility_type': 'seminar_hall',
        'block': 'Block-1',
        'floor': 'Ground',
        'room_number': 'SH-A',
        'capacity': 150,
        'description': 'Large seminar hall ideal for guest lectures, technical talks, orientation sessions, and club presentations. Equipped with professional AV setup.',
        'amenities': 'AC, Projector, Podium, Microphone System, 150 Seats, Whiteboard, WiFi, CCTV',
        'booking_advance_days': 14,
    },
    {
        'name': 'Seminar Hall B',
        'facility_type': 'seminar_hall',
        'block': 'Block-6',
        'floor': '1st',
        'room_number': 'SH-B',
        'capacity': 100,
        'description': 'Mid-sized seminar hall suitable for department events, panel discussions, and workshops.',
        'amenities': 'AC, Dual Projectors, Mic System, 100 Seats, Whiteboard, WiFi',
        'booking_advance_days': 10,
    },
    {
        'name': 'Seminar Hall C',
        'facility_type': 'seminar_hall',
        'block': 'UniPro',
        'floor': 'Ground',
        'room_number': 'SH-C',
        'capacity': 80,
        'description': 'Compact seminar hall for smaller events, paper presentations, and group discussions.',
        'amenities': 'AC, Projector, 80 Seats, Whiteboard, WiFi',
        'booking_advance_days': 7,
    },

    # ── Auditorium ─────────────────────────────────────────────────
    {
        'name': 'Main Auditorium',
        'facility_type': 'auditorium',
        'block': 'Auditorium',
        'floor': 'Ground',
        'room_number': 'AUD-1',
        'capacity': 2000,
        'description': 'LPU\'s grand main auditorium used for major cultural events, convocations, tech fests, and large-scale competitions. Features a professional stage, backstage facilities, and cutting-edge sound/light systems.',
        'amenities': 'AC, Professional Stage, LED Displays, Sound System, Green Room, Dressing Rooms, 2000 Seats, WiFi, CCTV, Generator Backup',
        'booking_advance_days': 30,
    },
    {
        'name': 'Mini Auditorium',
        'facility_type': 'auditorium',
        'block': 'Block-7',
        'floor': 'Ground',
        'room_number': 'MINI-AUD',
        'capacity': 300,
        'description': 'Smaller auditorium suitable for department-level functions, award ceremonies, cultural nights, and drama performances.',
        'amenities': 'AC, Stage, Projector, Sound System, 300 Seats, WiFi, Backstage Area',
        'booking_advance_days': 14,
    },

    # ── DSW Room ───────────────────────────────────────────────────
    {
        'name': 'DSW Conference Room',
        'facility_type': 'dsw_room',
        'block': 'DSW',
        'floor': 'Ground',
        'room_number': 'DSW-01',
        'capacity': 20,
        'description': 'Official DSW office conference room for student welfare meetings, club registrations, disciplinary hearings, and admin-student interaction sessions.',
        'amenities': 'AC, Conference Table, Projector, Whiteboard, WiFi, 20 Seats',
        'booking_advance_days': 7,
    },

    # ── Conference Rooms ───────────────────────────────────────────
    {
        'name': 'Faculty Conference Room',
        'facility_type': 'conference_room',
        'block': 'Main-Block',
        'floor': '2nd',
        'room_number': '201',
        'capacity': 25,
        'description': 'Professional conference room for faculty-student meetings, project reviews, and committee discussions.',
        'amenities': 'AC, Projector, Video Conferencing, Whiteboard, 25 Seats, WiFi',
        'booking_advance_days': 7,
    },
    {
        'name': 'Innovation Hub - Meeting Room',
        'facility_type': 'conference_room',
        'block': 'UniPro',
        'floor': '1st',
        'room_number': 'IH-MR',
        'capacity': 15,
        'description': 'Modern meeting room inside the Innovation Hub for startup pitches, mentorship sessions, and collaborative project discussions.',
        'amenities': 'AC, Smart TV, Whiteboard, Video Call Setup, 15 Seats, High-Speed WiFi',
        'booking_advance_days': 5,
    },

    # ── Project Rooms ──────────────────────────────────────────────
    {
        'name': 'Project Room - Engineering',
        'facility_type': 'project_room',
        'block': 'Block-8',
        'floor': '1st',
        'room_number': 'PR-101',
        'capacity': 20,
        'description': 'Dedicated project room for final-year engineering project teams with workbenches, tools, and storage lockers.',
        'amenities': 'AC, Workbenches, Tools Cabinet, Projector, WiFi, Storage Lockers, Whiteboard',
        'booking_advance_days': 7,
    },
    {
        'name': 'Project Room - CS & IT',
        'facility_type': 'project_room',
        'block': 'Block-3',
        'floor': '3rd',
        'room_number': 'PR-305',
        'capacity': 15,
        'description': 'Quiet project workspace for software development teams, final-year project work, and thesis writing.',
        'amenities': 'AC, 10 Workstations, Projector, Whiteboard, WiFi, 24x7 Access (with approval)',
        'booking_advance_days': 7,
    },
]


class Command(BaseCommand):
    help = 'Seeds the database with sample LPU campus facilities'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing facilities before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            count = Facility.objects.count()
            Facility.objects.all().delete()
            self.stdout.write(self.style.WARNING(f'Cleared {count} existing facilities.'))

        created = 0
        skipped = 0

        for data in FACILITIES:
            obj, was_created = Facility.objects.get_or_create(
                name=data['name'],
                block=data['block'],
                defaults={**data, 'is_available': True},
            )
            if was_created:
                created += 1
                self.stdout.write(f"  ✔  Created: {obj.name} — {obj.block}")
            else:
                skipped += 1
                self.stdout.write(f"  –  Skipped (exists): {obj.name}")

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(
            f'Done! {created} facilities created, {skipped} already existed.'
        ))

