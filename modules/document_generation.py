Document Generation Module
"""
import streamlit as st
from database.models import Template, Matter, GeneratedDocument, Client
from utils.document_generator import generate_document_from_template, add_signature_blocks
from utils.audit import log_action
from config.settings import GENERATED_DIR, FIRM_NAME, FIRM_ADDRESS, FIRM_PHONE, FIRM_EMAIL
from datetime import datetime
import os


def generate_document_workflow(db):
    """Main document generation workflow"""
    st.subheader("📋 Generate Document")
    
    # Step 1: Select Template
    st.markdown("### Step 1: Select Template")
    templates = Template.get_all(db)
    
    if not templates:
        st.warning("No templates available. Please upload a template first.")
        return
    
    template_options = {t['name']: t['id'] for t in templates}
    selected_template_name = st.selectbox("Choose Template", list(template_options.keys()))
    template_id = template_options[selected_template_name]
    template = Template.get_by_id(db, template_id)
    
    # Step 2: Select Client & Matter
    st.markdown("### Step 2: Select Client & Matter")
    col1, col2 = st.columns(2)
    
    with col1:
        clients = Client.get_all(db)
        client_options = {c['name']: c['id'] for c in clients}
        selected_client_name = st.selectbox("Select Client", list(client_options.keys()))
        client_id = client_options[selected_client_name]
    
    with col2:
        if client_id:
            client = Client.get_by_id(db, client_id)
            matters = Matter.get_by_client(db, client_id)
            matter_options = {m['title']: m['id'] for m in matters}
            
            if matter_options:
                selected_matter_name = st.selectbox("Select Matter", list(matter_options.keys()))
                matter_id = matter_options[selected_matter_name]
            else:
                st.warning("No matters found for this client")
                matter_id = None
    
    # Step 3: Fill Intake Form
    st.markdown("### Step 3: Complete Intake Form")
    
    if template.intake_form_config:
        merge_data = {}
        for field in template.intake_form_config:
            merge_field = field.get("merge_field")
            label = field.get("label", merge_field)
            field_type = field.get("field_type", "text")
            required = field.get("required", False)
            
            if field_type == "text":
                merge_data[merge_field] = st.text_input(
                    label,
                    key=merge_field,
                    help=f"Maps to: {merge_field}"
                )
            elif field_type == "textarea":
                merge_data[merge_field] = st.text_area(
                    label,
                    key=merge_field,
                    help=f"Maps to: {merge_field}"
                )
            elif field_type == "number":
                merge_data[merge_field] = st.number_input(
                    label,
                    key=merge_field,
                    help=f"Maps to: {merge_field}"
                )
            elif field_type == "date":
                merge_data[merge_field] = st.date_input(
                    label,
                    key=merge_field,
                    help=f"Maps to: {merge_field}"
                )
            elif field_type == "dropdown":
                merge_data[merge_field] = st.selectbox(
                    label,
                    field.get("options", []),
                    key=merge_field,
                    help=f"Maps to: {merge_field}"
                )
            elif field_type == "checkbox":
                merge_data[merge_field] = st.checkbox(
                    label,
                    key=merge_field,
                    help=f"Maps to: {merge_field}"
                )
            
            if required and not merge_data.get(merge_field):
                st.error(f"{label} is required")
    else:
        st.info("This template has no intake form configured yet.")
        merge_data = {}
        for field in template.merge_fields:
            merge_data[field] = st.text_input(f"{field}", key=field)
    
    # Step 4: Configure Output
    st.markdown("### Step 4: Document Settings")
    col1, col2 = st.columns(2)
    
    with col1:
        output_format = st.multiselect(
            "Output Format",
            ["DOCX", "PDF"],
            default=["DOCX"]
        )
        include_signature = st.checkbox("Include Signature Blocks", value=True)
    
    with col2:
        signature_data = []
        if include_signature:
            st.write("**Signature Blocks**")
            num_signatures = st.number_input("Number of Signatures", 1, 3, 1)
            for i in range(num_signatures):
                with st.expander(f"Signature {i+1}"):
                    name = st.text_input(f"Name {i+1}", key=f"sig_name_{i}")
                    title = st.text_input(f"Title {i+1}", key=f"sig_title_{i}")
                    if name:
                        signature_data.append({"name": name, "title": title})
    
    # Step 5: Generate
    if st.button("🚀 Generate Document", type="primary"):
        with st.spinner("Generating document..."):
            # Validate
            if not matter_id or not template_id:
                st.error("Please select both client and matter")
                return
            
            if not merge_data or any(not v for v in merge_data.values()):
                st.error("Please complete all required fields")
                return
            
            # Create firm info
            firm_info = {
                "firm_name": FIRM_NAME,
                "firm_address": FIRM_ADDRESS,
                "firm_phone": FIRM_PHONE,
                "firm_email": FIRM_EMAIL,
            }
            
            # Generate document
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"{template['name'].replace(' ', '_')}_{timestamp}"
            
            for fmt in output_format:
                ext = ".docx" if fmt == "DOCX" else ".pdf"
                output_path = GENERATED_DIR / f"{base_filename}{ext}"
                
                success = generate_document_from_template(
                    str(template['file_path']),
                    merge_data,
                    str(output_path),
                    firm_info
                )
                
                if success:
                    # Persist generated document
                    doc_id = GeneratedDocument.create(
                        db,
                        template_id,
                        matter_id,
                        client_id,
                        st.session_state.user_id,
                        f"{base_filename}{ext}",
                        str(output_path),
                        fmt,
                        merge_data=merge_data,
                        status="generated"
                    )
                    
                    # Log action
                    log_action(
                        db, st.session_state.user_id,
                        action="generate_document",
                        entity_type="GeneratedDocument",
                        entity_id=doc_id,
                        description=f"Generated {fmt} document from template: {template['name']}",
                        changes={"template_id": template_id, "matter_id": matter_id}
                    )
                    
                    # Offer download
                    with open(output_path, "rb") as f:
                        st.download_button(
                            label=f"📥 Download {fmt}",
                            data=f.read(),
                            file_name=f"{base_filename}{ext}",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document" if fmt == "DOCX" else "application/pdf"
                        )
                    
                    st.success(f"✅ {fmt} document generated successfully!")

                    # E-sign flow
                    try:
                        from utils.docusign_integration import DocuSignIntegration, is_docusign_enabled
                        if is_docusign_enabled():
                            st.markdown("---")
                            st.info("DocuSign integration is enabled. You can send this document for signature.")
                            with st.form(f"esign_form_{doc_id}"):
                                recipient_email = st.text_input("Recipient Email")
                                recipient_name = st.text_input("Recipient Name")
                                send = st.form_submit_button("Send for E-signature")
                                if send:
                                    ds = DocuSignIntegration()
                                    result = ds.send_for_signature(str(output_path), recipient_email, recipient_name)
                                    if result.get("status") == "sent":
                                        envelope_id = result.get("envelope_id")
                                        GeneratedDocument.update_status(db, doc_id, status="sent", esign_envelope_id=envelope_id, esign_status="sent")
                                        log_action(db, st.session_state.user_id, action="send_for_signature", entity_type="GeneratedDocument", entity_id=doc_id, description=f"Sent document {doc_id} for signature", changes={"envelope_id": envelope_id})
                                        st.success("Document sent for signature")
                                    else:
                                        st.error(f"Failed to send for signature: {result.get('error')}")
                        else:
                            st.info("DocuSign integration is not enabled in settings.")
                    except Exception as e:
                        # DocuSign integration module might be missing, or other runtime errors occurred.
                        st.warning(f"DocuSign e-signature functionality is currently unavailable due to an internal error. Please contact support if this persists. (Error: {e})")
                        log_action(db, st.session_state.user_id, action="docusign_integration_error", description=f"DocuSign integration failed during document generation: {e}", changes={"error_details": str(e)})


def view_generated_documents(db):
    """View all generated documents"""
    st.subheader("📁 Generated Documents")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.multiselect("Status", ["generated", "sent", "signed", "archived"], default=["generated"])
    
    with col2:
        templates = Template.get_all(db)
        template_names = [t['name'] for t in templates]
        template_filter = st.selectbox("Template", ["All"] + template_names)
    
    with col3:
        format_filter = st.multiselect("Format", ["DOCX", "PDF"], default=["DOCX", "PDF"])
    
    # Fetch recent documents and apply filters client-side
    documents = GeneratedDocument.list_recent(db, limit=200)
    filtered = []
    for doc in documents:
        if status_filter and doc['status'] not in status_filter:
            continue
        if template_filter != "All":
            # need template name
            t = Template.get_by_id(db, doc['template_id'])
            if not t or t['name'] != template_filter:
                continue
        if format_filter and doc['file_format'] not in format_filter:
            continue
        filtered.append(doc)
    
    if not filtered:
        st.info("No documents found")
        return
    
    # Display documents
    for doc in filtered:
        with st.expander(f"📄 {doc['file_name']}", expanded=False):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                t = Template.get_by_id(db, doc['template_id'])
                st.write(f"**Template:** {t['name'] if t else 'Unknown'}")
                m = Matter.get_by_id(db, doc['matter_id'])
                st.write(f"**Matter:** {m['title'] if m else 'Unknown'}")
                c = Client.get_by_id(db, doc['client_id'])
                st.write(f"**Client:** {c['name'] if c else 'Unknown'}")
                creator = User.get_by_id(db, doc['created_by_id'])
                st.write(f"**Generated By:** {creator['full_name'] if creator else 'Unknown'}")
            
            with col2:
                st.write(f"**Format:** {doc['file_format']}")
                st.write(f"**Status:** {doc['status']}")
                st.write(f"**Version:** {doc['version']}")
                st.write(f"**Created:** {doc['created_at']}")
            
            with col3:
                if os.path.exists(doc['file_path']):
                    with open(doc['file_path'], "rb") as f:
                        st.download_button(
                            label="📥 Download",
                            data=f.read(),
                            file_name=doc['file_name'],
                            key=f"download_{doc['id']}"
                        )
                else:
                    st.warning("File not found")