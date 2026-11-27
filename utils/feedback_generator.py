def generate_feedback(score, missing_skills):
    if score >= 75:
        feedback = "Excellent match! Your resume strongly aligns with the job requirements."
        suggestions = ["Polish your resume format.", "Highlight key achievements with numbers."]
    elif score >= 40:
        feedback = "Decent match. A few skill gaps to address before applying."
        suggestions = [
            f"Learn or add '{skill}' to your resume." for skill in missing_skills[:3]
        ]
    else:
        feedback = "Low match. Focus on building the core skills for this role."
        suggestions = [
            f"Study and gain experience in '{skill}'." for skill in missing_skills[:5]
        ]

    return feedback, suggestions
