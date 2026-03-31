# from unfold.admin import ModelAdmin
from django.contrib import admin
from django.contrib.admin import ModelAdmin
# from unfold.admin import ModelAdmin
from .models import CodeSubmission, Course, Document, Module, Lesson, Problem, TestCaseResult, TestCase, Video, YoutubeVideo

class ModuleInline(admin.TabularInline):
    model = Module

class TestCaseInline(admin.TabularInline):
    model = TestCase
    extra = 1

class LessonInline(admin.TabularInline):
    model = Lesson

@admin.register(Course)
class CourseAdmin(ModelAdmin):
    inlines = [ModuleInline]

@admin.register(Module)
class ModuleAdmin(ModelAdmin):
    inlines = [LessonInline]

@admin.register(Document)
class DocumentAdmin(ModelAdmin):
    pass



@admin.register(Lesson)
class LessonAdmin(ModelAdmin):
    search_fields = ['title']

@admin.register(Video)
class VideoAdmin(ModelAdmin):
    autocomplete_fields = ['lesson']

@admin.register(YoutubeVideo)
class YoutubeVideoAdmin(ModelAdmin):
    pass

@admin.register(Problem)
class ProblemAdmin(ModelAdmin):
    inlines = [TestCaseInline]

@admin.register(TestCase)
class TestCaseAdmin(ModelAdmin):
    pass

@admin.register(CodeSubmission)
class CodeSubmissionAdmin(ModelAdmin):
    list_display = ['problem', 'user']

@admin.register(TestCaseResult)
class TestCaseResultResultAdmin(ModelAdmin):
    list_display = ['submission', "status"]


# @admin.register(Problem)
# class ProblemAdmin(admin.ModelAdmin):
#     pass