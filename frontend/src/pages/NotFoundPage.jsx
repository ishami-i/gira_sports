import { Link } from "react-router-dom";
import { Page, PageTitle } from "../components/ui";

const NotFoundPage = () => (
  <Page narrow>
    <PageTitle kicker="404">Page not found</PageTitle>
    <p className="text-muted">That page doesn't exist or has moved. <Link to="/home" className="underline">Back to the home page</Link>.</p>
  </Page>
);

export default NotFoundPage;
